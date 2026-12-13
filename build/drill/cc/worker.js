"use strict";
/* ==========================================================================
   C CHECK · WORKER (PLAN-c-drill-exam.md B5)
   Compiles one C program with xcc's cc.wasm, then runs it. Both run over a
   WASI preview1 shim with a file system in memory, so nothing leaves the tab.
   · in:  {type:"load", manifest, gz}   once: the bundle (gzip, cc/bundle.py)
          {type:"run", src, stdin, args}
   · out: {type:"loaded", ms} | {type:"failed", err} | {type:"started"}
          {type:"done", phase:"ok"|"compile"|"run", out, err, code, compileMs, runMs}
   · the page times the program from "started" and terminates this worker at
     its limit, so a slow start-up is never reported as an endless loop
   Under node (cc.test.js) the same code is a module: load() and check().
   ========================================================================== */
const ERR = { BADF: 8, INVAL: 28, ISDIR: 31, NOENT: 44, NOSYS: 52, SPIPE: 70 };
const OUT_CAP = 1 << 20;   // bytes on stdout + stderr before a run is stopped
const enc = new TextEncoder();
class Exit { constructor(code) { this.code = code; } }

let BASE = null;     // Map path -> {buf, size, ro}: the bundle, never written
let CC = null;       // the compiler, compiled once per worker
let LOADING = null;

async function load({ manifest, gz }) {
  const t0 = performance.now();
  const ds = new Blob([gz]).stream().pipeThrough(new DecompressionStream("gzip"));
  const all = new Uint8Array(await new Response(ds).arrayBuffer());
  BASE = new Map();
  for (const [p, [o, n]] of Object.entries(manifest)) BASE.set(p, { buf: all.subarray(o, o + n), size: n, ro: true });
  CC = await WebAssembly.compile(BASE.get("/usr/bin/cc").buf);
  return Math.round(performance.now() - t0);
}

// One process. fds 3 and 4 are the preopens "/" and "."; xcc's libc sends an
// absolute path to the first and a relative one to the second.
function wasi(argv, stdin, files) {
  let mem = null;
  const view = () => new DataView(mem.buffer);
  const bytes = () => new Uint8Array(mem.buffer);
  const text = (p, n) => new TextDecoder().decode(bytes().subarray(p, p + n));
  const PREOPEN = { 3: "/", 4: "." }, ROOT = { 3: "/", 4: "/work/" };
  const fds = new Map();
  let nextFd = 5, inPos = 0, outBytes = 0;
  const out = [], err = [];
  const pathOf = (dirfd, p, n) => (dirfd in ROOT ? ROOT[dirfd] + text(p, n) : null);
  const isDir = path => { const d = path.replace(/\/?$/, "/"); for (const k of files.keys()) if (k.startsWith(d)) return true; return false; };
  const stat = (p, type, size) => {
    const v = view();
    for (let i = 0; i < 64; i += 8) v.setBigUint64(p + i, 0n, true);
    v.setUint8(p + 16, type); v.setBigUint64(p + 24, 1n, true); v.setBigUint64(p + 32, BigInt(size), true);
  };
  const iovs = (p, n, each) => {   // each(chunk) returns bytes moved; a short move stops
    let total = 0;
    for (let i = 0; i < n; i++) {
      const v = view(), b = v.getUint32(p + 8 * i, true), l = v.getUint32(p + 8 * i + 4, true);
      const k = each(bytes().subarray(b, b + l));
      total += k;
      if (k < l) break;
    }
    return total;
  };
  // A handle holds its file, not a path: xcc's tmpfile() unlinks a file it
  // keeps open and writes through. A write to a bundle file copies it first.
  const writable = h => {
    if (h.file.ro) { const c = { buf: h.file.buf.slice(0, h.file.size), size: h.file.size }; if (files.get(h.path) === h.file) files.set(h.path, c); h.file = c; }
    return h.file;
  };
  const imp = {
    args_sizes_get(pc, ps) { const v = view(); v.setUint32(pc, argv.length, true); v.setUint32(ps, argv.reduce((s, a) => s + enc.encode(a).length + 1, 0), true); return 0; },
    args_get(pv, pb) {
      for (const a of argv) { view().setUint32(pv, pb, true); pv += 4; const e = enc.encode(a); bytes().set(e, pb); pb += e.length; bytes()[pb++] = 0; }
      return 0;
    },
    fd_prestat_get(fd, p) { if (!(fd in PREOPEN)) return ERR.BADF; view().setUint8(p, 0); view().setUint32(p + 4, PREOPEN[fd].length, true); return 0; },
    fd_prestat_dir_name(fd, p, n) { if (!(fd in PREOPEN)) return ERR.BADF; bytes().set(enc.encode(PREOPEN[fd]).subarray(0, n), p); return 0; },
    path_open(dirfd, _dirflags, p, n, oflags, _rb, _ri, fdflags, pfd) {
      const path = pathOf(dirfd, p, n);
      if (path === null) return ERR.BADF;
      if (!files.has(path) || oflags & 8) {          // 1 CREAT, 8 TRUNC
        if (!files.has(path) && !(oflags & 1)) return isDir(path) ? ERR.ISDIR : ERR.NOENT;
        files.set(path, { buf: new Uint8Array(256), size: 0 });
      }
      const fd = nextFd++;
      fds.set(fd, { path, file: files.get(path), pos: 0, append: !!(fdflags & 1) });
      view().setUint32(pfd, fd, true);
      return 0;
    },
    fd_read(fd, iv, n, pn) {
      let got;
      if (fd === 0) {
        got = iovs(iv, n, b => { const k = Math.min(b.length, stdin.length - inPos); b.set(stdin.subarray(inPos, inPos + k)); inPos += k; return k; });
      } else {
        const h = fds.get(fd); if (!h) return ERR.BADF;
        const f = h.file;
        got = iovs(iv, n, b => { const k = Math.max(0, Math.min(b.length, f.size - h.pos)); b.set(f.buf.subarray(h.pos, h.pos + k)); h.pos += k; return k; });
      }
      view().setUint32(pn, got, true);
      return 0;
    },
    fd_write(fd, iv, n, pn) {
      let put;
      if (fd === 1 || fd === 2) {
        put = iovs(iv, n, b => { (fd === 1 ? out : err).push(b.slice()); outBytes += b.length; return b.length; });
        if (outBytes > OUT_CAP) throw new Exit("cap");
      } else {
        const h = fds.get(fd); if (!h) return ERR.BADF;
        const f = writable(h);
        if (h.append) h.pos = f.size;
        put = iovs(iv, n, b => {
          const end = h.pos + b.length;
          if (end > f.buf.length) { const nb = new Uint8Array(Math.max(end, 2 * f.buf.length)); nb.set(f.buf.subarray(0, f.size)); f.buf = nb; }
          f.buf.set(b, h.pos); h.pos = end; f.size = Math.max(f.size, end);
          return b.length;
        });
      }
      view().setUint32(pn, put, true);
      return 0;
    },
    fd_seek(fd, off, whence, pnew) {
      const h = fds.get(fd); if (!h) return fd < 3 ? ERR.SPIPE : ERR.BADF;
      const pos = (whence === 0 ? 0 : whence === 1 ? h.pos : h.file.size) + Number(off);
      if (pos < 0) return ERR.INVAL;
      h.pos = pos; view().setBigUint64(pnew, BigInt(pos), true);
      return 0;
    },
    fd_close(fd) { return fds.delete(fd) ? 0 : ERR.BADF; },
    fd_filestat_get(fd, p) {
      if (fd < 3) { stat(p, 2, 0); return 0; }
      const h = fds.get(fd); if (!h) return ERR.BADF;
      stat(p, 4, h.file.size); return 0;
    },
    path_filestat_get(dirfd, _fl, p, n, ps) {
      const path = pathOf(dirfd, p, n); if (path === null) return ERR.BADF;
      if (files.has(path)) { stat(ps, 4, files.get(path).size); return 0; }
      if (isDir(path)) { stat(ps, 3, 0); return 0; }
      return ERR.NOENT;
    },
    path_unlink_file(dirfd, p, n) { const path = pathOf(dirfd, p, n); return path !== null && files.delete(path) ? 0 : ERR.NOENT; },
    random_get(p, n) { for (let i = 0; i < n; i += 65536) crypto.getRandomValues(bytes().subarray(p + i, p + Math.min(n, i + 65536))); return 0; },
    clock_time_get(_id, _prec, p) { view().setBigUint64(p, BigInt(Math.round((performance.timeOrigin + performance.now()) * 1e6)), true); return 0; },
    proc_exit(code) { throw new Exit(code); },
  };
  const joined = chunks => { const all = new Uint8Array(chunks.reduce((s, c) => s + c.length, 0)); let o = 0; for (const c of chunks) { all.set(c, o); o += c.length; } return new TextDecoder().decode(all); };
  return { imp, setMemory: m => { mem = m; }, result: () => ({ out: joined(out), err: joined(err) }) };
}

async function exec(mod, argv, stdin, files) {
  const w = wasi(argv, stdin, files);
  const ns = {};
  for (const i of WebAssembly.Module.imports(mod)) if (i.module === "wasi_snapshot_preview1") ns[i.name] = w.imp[i.name] || (() => ERR.NOSYS);
  const inst = await WebAssembly.instantiate(mod, { wasi_snapshot_preview1: ns });
  w.setMemory(inst.exports.memory);
  let code = 0, trap = "";
  try { inst.exports._start(); } catch (e) {
    if (e instanceof Exit && e.code === "cap") trap = "Stopped: more than 1 MB of output.";
    else if (e instanceof Exit) code = e.code;
    else trap = String((e && e.message) || e);
  }
  return { code, trap, ...w.result() };
}

// One check: compile src as main.c, then run a.wasm with stdin and args.
// started() is called between the two, when the program's clock starts.
async function check(m, started = () => {}) {
  const files = new Map(BASE);
  const code = enc.encode(m.src);
  files.set("/work/main.c", { buf: code, size: code.length });
  const t0 = performance.now();
  const c = await exec(CC, ["cc", "-o", "a.wasm", "main.c"], new Uint8Array(0), files);
  const compileMs = Math.round(performance.now() - t0);
  const a = files.get("/work/a.wasm");
  if (c.trap || c.code !== 0 || !a) return { phase: "compile", out: "", err: c.err + c.trap, code: c.code, compileMs, runMs: 0 };
  const prog = await WebAssembly.compile(a.buf.subarray(0, a.size));
  files.delete("/work/a.wasm"); files.delete("/work/main.c");   // the program starts in an empty folder
  started();
  const t1 = performance.now();
  const r = await exec(prog, ["a.wasm", ...(m.args || [])], enc.encode(m.stdin || ""), files);
  return { phase: r.trap ? "run" : "ok", out: r.out, err: r.err + r.trap, code: r.code, compileMs, runMs: Math.round(performance.now() - t1) };
}

if (typeof module === "object" && module.exports) {
  module.exports = { load, check };
} else {
  self.onmessage = async ({ data: m }) => {
    if (m.type === "load") {
      LOADING = load(m);
      LOADING.then(ms => postMessage({ type: "loaded", ms }), e => postMessage({ type: "failed", err: String((e && e.message) || e) }));
      return;
    }
    try { await LOADING; } catch { return; }   // "failed" was already sent
    postMessage({ type: "done", ...(await check(m, () => postMessage({ type: "started" }))) });
  };
}
