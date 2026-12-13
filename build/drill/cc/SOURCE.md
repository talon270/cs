# xcc in the C drill — source, build and limits

Written 2026-12-11, after the B1 spike in `../../../PLAN-c-drill-exam.md`.
Updated 2026-12-12 for B5, which embeds the bundle and adds the check: a third
patch (guard bytes in `malloc`), the rebuilt compiler, and this folder's files.

| File | What it is |
|---|---|
| `bundle.json` | the 31 files the page runs, as one gzip blob in base64 with a manifest; `build_drill.py` embeds it as it is |
| `bundle.py` | writes `bundle.json` from a checkout built as below |
| `worker.js` | the Web Worker: the WASI shim, compile, then run; under node, the same code is a module for `../cc.test.js` |
| `cc.js` | the page side, `Drill.cc.run`: the Blob-URL worker, the 3 s limit, the fallback when it cannot start |
| `LICENSE-xcc` | xcc's MIT notice, embedded beside the bundle |
| `xcc-libc.patch` | the three patches below, as one `git diff` |

**The page's C compiler is xcc, built here from source at one pinned commit,
with two patches to its C library.** xcc compiles C to WebAssembly, and the
compiler itself runs as WebAssembly, so a code card can be compiled and run
inside the page from `file://`, with no network. Clang built for WebAssembly
is tens of MB. The xcc bundle is 209,248 B as base64.

## Source

| | |
|---|---|
| Repository | `https://github.com/tyfkda/xcc` |
| Commit | `465449dbfa2be73b8d9bd867f7c8b9af76d27438`, 2026-12-10, "Raise error instead of assertion". The repository has no releases |
| Licence | MIT, "Copyright (c) 2024 tyfkda". The notice travels with the compiled files: the page carries it next to the bundle |
| Patch | `xcc-libc.patch`, below: `libsrc/stdio/vfscanf.c`, `libsrc/_wasm/unistd/brk.c`, `libsrc/stdlib/malloc.c` and `libsrc/stdlib/realloc.c` |

## Build

Needs gcc, make and `llvm-ar`. Takes about 7 s on this machine.

```sh
git clone https://github.com/tyfkda/xcc.git && cd xcc
git checkout 465449dbfa2be73b8d9bd867f7c8b9af76d27438
git apply <this folder>/xcc-libc.patch
make wcc        # a native compiler that emits WebAssembly, and lib/wlibc.a
make wcc-gen2   # the compiler compiled by itself to WebAssembly: cc.wasm
python3 <this folder>/bundle.py .    # writes <this folder>/bundle.json
```

On 2026-12-12 these steps, run on a fresh clone, wrote a `bundle.json`
identical byte for byte to the one in this folder. The compiler is built
after the patch, so it runs on the guarded `malloc` too: all 124 programs of
the check compiled with it.

The bundle is the 31 files that xcc's own `src/wcc/www/lib_list.json` names,
at the paths the compiler expects: `/usr/bin/cc` (cc.wasm), `/usr/include/…`
and `/usr/lib/wcrt0.a` and `wlibc.a`. Under `__wasm` the compiler takes
`/usr` as its root (`src/wcc/wcc.c:698`).

| File | Bytes | sha256, first 16 |
|---|---|---|
| `cc.wasm` | 349,335 | `8d5acf65cb9679ae` |
| `lib/wcrt0.a` | 1,130 | `86b31719c69a64ef` |
| `lib/wlibc.a` | 78,482 | `5c237d5f2c3fddb4` |
| all 31 files | 462,258 raw; 157,999 gzip; 210,668 base64 | |

B1 measured the build before the third patch: `cc.wasm` 348,398 B
(`7b0ea303b045c8ac`), `wlibc.a` 77,110 B (`d8bb6f083aa52e48`).

## The three patches, and why

**`scanf` reads `%c`, stops `%s` at end of input, and returns `EOF`.** xcc's
`vfscanf.c` had no `%c` at all, skipped white space before every conversion,
stopped `%s` on a `'\0'` byte instead of at end of input, and returned 0
where C11 (7.21.6.2p16) says `EOF`. Of 14 small `scanf` programs, 5 printed
what gcc prints before the patch and 14 after. Without it, the card
`r14.stdin-words` loops for ever, filling its word with `0xFF` bytes, and
`r02.leftover-newline` reads 0 where gcc reads the newline, 10. So does
every `while (scanf(…) != EOF)` loop a student writes.

**The heap stops at 64 MB, and a failed grow fails.** xcc's `brk` ignored a
failed `memory.grow` and had no ceiling. A `malloc` loop grew a program's
memory to 4,080 MB before it got `NULL`, inside a worker that shares the
tab's process. Patched, it gets `NULL` after 63 MB, as the verifier's
`allocator_may_return_null=1` gives `NULL` instead of a crash. Card programs
use kilobytes.

**`malloc` keeps guard bytes, and stops a program that writes past a
block.** xcc has no sanitizer, so B1 found a wrong answer to `r13.my-strdup`
— `malloc(strlen(s) - 1)` — that printed the right output. Each block in use
now keeps the size asked for in its header and 8 bytes of `0xFD` after it.
`free` checks them, and so does `exit` for every block still in use; a
damaged guard, or a `free` of a block not in use, writes `heap check: …` to
stderr and stops with status 134, as AddressSanitizer stops gcc. A run that
exits with any status but 0 is never a match. `realloc` copies the size asked
for. Measured under node: that `r13.my-strdup` answer, a write of 6 bytes into
`malloc(5)` and a double `free` each stop with 134; a program that grows and
shrinks 200 blocks and a `realloc` exits 0; the 64 MB ceiling still holds.

## Where xcc and gcc disagree — measured, not fixed

The B1 census ran every program the drill proves under gcc and clang through
xcc as well: 146 of 151 output cards and 55 of 56 code cards print the same.

| Difference | Cards that show it |
|---|---|
| WebAssembly here is 32-bit: `long` and every pointer are 4 bytes, not 8 | `r11.fact-rec` prints 2004310016 for 15!; `r06.t10`, `r08.sizeof-ptr` and `r13.sizeof-heap` print 4 for a pointer |
| `sizeof('A')` is 1; C says a character constant is an `int`, 4 | `r02.char-string-size` |
| A `float` constant compared with a `double` keeps double precision, so `0.1 == 0.1f` is 1 | `r02.t31` |
| No sanitizer: a read past an array goes unseen. A write past a `malloc` block is now caught at `free` or `exit` (the third patch) | B1: 5 of 67 wrong answers by rule printed the right output under xcc. B5 caught all but one: `r13.my-strdup` by the guard, `r06.above-avg`, `r09.find` and `r12.find-roll` by a value past the array in their tests. `r09.selection-sort`'s one-pass-too-many reads `a[n]` and writes it back unchanged, which no output shows; the page says so beside its match |
| 11 of 105 common library functions are missing: `ferror`, `rewind`, `clearerr`, `abort`, `system`, `div`, `hypot`, `trunc`, `cbrt`, `clock`, `difftime` | none: no card, lesson or explanation uses one. A compile error that names one is shown as "xcc lacks `rewind()` — mark yourself", not as a miss |

**So the page uses xcc as a grader for cards whose model answer it has
proved, never as a statement of what C does.** Output cards stay marked
against gcc's text. A code card whose model answer xcc cannot print stays
self-marked, by name: today that is `r11.fact-rec`, listed in `CC_SELF` in
`build_drill.py`. `verify_drill.py --cc` fails if a listed card starts to
match, or an unlisted one stops.
