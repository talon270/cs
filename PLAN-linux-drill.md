# Linux drill — plan

Written 2026-12-12, against `build/build_drill.py` (635 lines, with the
`COURSES` table for `c` and `java` and the dark-palette hook), `build/verify_drill.py`
(2,186 lines), `build/drill_java.py` (304 lines) and `build/drill/shell.html`
(1,457 lines), all as they stand uncommitted on branch `csd101-vacation`.

Method: read `PLAN-c-drill.md` (with *What shipped differently*),
`PLAN-java-drill.md` in full, `PLAN-c-drill-machines.md` (Phase 0, machine
language, spike, Part A headings), `PLAN-c-drill-batches.md` (decisions, global
constraints, the nine batch steps) and `PLAN-c-drill-dark.md` (tokens, Part A).
Read the head of `PLAN-c-drill-exam.md` for its status. Mapped the engine's
course hooks with `grep` (`COURSES`, `content()`, `tool_versions`, `authored`,
`assemble`, `SENTINELS`, `content_java`). Read the three sources: the guide's
11 sections and 72 code panels (section word counts, every `useradd`,
`hostnamectl`, `smbpasswd` and address it names), the cheatsheet's 14 section
titles, and the audit in full. Ran eleven spikes in the session scratchpad
(`linux-spike/`), quoted under *Spike* below. Toolchain: bubblewrap 0.13.1,
util-linux `unshare`, bash 5.3.20, fish 4.9.3, coreutils 9.12, iproute2 7.3.0,
procps-ng 4.0.7, smbclient 4.25.1, systemd 262; no `testparm`, no libfaketime.

**Status, 2026-12-13: shipped.** `linux-drill.html` holds all 18 rounds and 266 cards (59 code, 78 mcq, 129 out), 30 of them `unproven`. Parts A and B below are the plan as written on 2026-12-12; *What shipped differently*, *W3 and lanes, 2026-12-13* and the Gate 2 checklist say what changed and what ran.

> For agentic workers: one window per batch row at the end of Part B, with
> `superpowers:executing-plans`. Steps use `- [ ]`. Do not commit — commits
> happen only when asked.

**Goal:** one offline file, `linux-drill.html`, that teaches Linux on Arch from
zero to a working Samba share in 18 rounds (Learn, then Quiz) and keeps every
question alive with SM-2 review — the C drill's engine, a third course.

**Architecture:** a third row in `COURSES`. `sched.js`, `shell.html` and the
dark-palette hook are shared as they are. Linux content lives in
`build/drill-linux/`, one file per round, so two writing lanes never edit the
same file. Every output on a card or in a lesson is printed by a run in a
bubblewrap sandbox (*the box*): fixed users, a fixed clock, a terminal 80
columns wide, no network, no host names.

**Tech stack:** vanilla HTML/CSS/JS in the page; Python 3 build and verify
scripts; `unshare --map-auto` + `bwrap` for content proof; node for the
scheduler check; Playwright for the page check.

---

## Phase 0 — shape

| Question | Answer |
|---|---|
| **Who opens it, and when?** | You, daily, for about 20 minutes of review, and every 2–3 days for one new round. The same rhythm as the C and Java drills. It opens on what is due today. |
| **The one thing it must never get wrong** | **A card's schedule**, as in both drills. Second: **it must never show an output the box did not print.** A card about a command the box cannot run (`systemctl start`, `pacman -Syu`) shows no output and says "not run here". Third: **nothing from this machine reaches the public repo** — no host name, address, user name or home path (A8). |
| **Honest confidence of the central number** | "Due today" is exact. Accuracy is first-attempt only. Code cards are self-marked and say so. An output is exact *for the box*; where the box differs from your machine (tmpfs, not btrfs; `ada`, not you; no systemd), the lesson says how, in the sentence that shows the output. |
| **What it does when its source dies** | Content is baked in. At verify time, a missing `bwrap`, `newuidmap` or subordinate-id range refuses the run with the reason; it never falls back to a weaker box. |

**There is no Linux course and no exam.** The sources are your own Arch and
Samba notes, so this drill answers *retain it for months*, like the C drill.

---

## Spike — what is already proven

Run 2026-12-12 in `/tmp/claude-1000/s/208757196098/scratchpad/linux-spike/`. A
reboot can clear it, so the box script and every result are repeated here.

**The box, as spiked.** `etc/passwd` holds `root` 0, `ada` 1000, `lin` 1001,
`nobody` 65534; `etc/group` holds `root`, `ada`, `lin`, `share` 1100
(members `ada,lin`), `nogroup`.

```bash
exec unshare --user --map-root-user --map-auto -- \
 bwrap --tmpfs / --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib \
  --symlink usr/lib /lib64 --symlink usr/bin /sbin \
  --dir /etc --ro-bind $S/etc/passwd /etc/passwd --ro-bind $S/etc/group /etc/group \
  --dev /dev --proc /proc --tmpfs /tmp --dir /work --chdir /work \
  --ro-bind "$script" /run.sh --unshare-pid --unshare-uts --hostname drillbox \
  --die-with-parent --clearenv --setenv PATH /usr/bin --setenv TZ UTC \
  --setenv LC_ALL C --setenv HOME /work "$@" /usr/bin/bash /run.sh
```

| # | Spike | What it printed | Verdict |
|---|---|---|---|
| 1 | Fixed user and group names in `ls -l` | `-rw-r--r-- 1 root root   0 Jan  1 09:00 a.txt` / `-rw-r--r-- 1 lin  share  0 Jan  1 09:00 b.txt` / `drwxrws--- 2 ada  share 40 Jan  1 09:00 share`. First try `bwrap --dev-bind / /` failed: `bwrap: Can't create file /work: Permission denied`; the minimal root above fixed it | **Works**, with `--map-auto` (A1). `/etc/subuid` holds a 65,536-id range; `newuidmap` has `cap_setuid=ep` |
| 1b | `id` as root in the box | `uid=0(root) gid=0(root) groups=0(root),65534(nogroup)` — a host group leaks in as `nogroup` | Run cards as `ada` instead: `setpriv --reuid 1000 --regid 1000 --init-groups id` printed `uid=1000(ada) gid=1000(ada) groups=1000(ada),1100(share)` |
| 2 | tmpfs block counts, `--size 8388608 --tmpfs /work` | `ls -ls`: `total 12`, `8 … 5000 … big.bin`, `0 drwxr-xr-x 2 root root  640 … d` (30 entries), `4 … 5 … five.txt`; `stat`: five.txt `blocks=8`, big.bin `blocks=16`, d `size=640 blocks=0`; `df`: `tmpfs 8192 12 8180 1% /work`; `df -h`: `8.0M 12K 8.0M` | **Works and repeats**: two runs, md5 `b8b92088…` both. But a tmpfs directory is 40 bytes plus 20 per entry, not ext4's 4096, and your `/home` is btrfs (A7) |
| 3 | PID namespace for `ps` | `ps -eo pid,ppid,user,stat,comm`: 19 of 20 runs printed `S<` for every process, 1 printed `SN` for `bwrap`. After `renice -n 0`: 29 of 30 the same, 1 with `S<` on `bash` and `ps`. With the `s` column in place of `stat`: **30 of 30 identical**: `1 0 root S bwrap` / `2 1 root S bash` / `3 2 root S sleep` / `5 2 root R ps`; `my pid: 2` | **Works with the `s` column only** (A3). `ananicy-cpp` is active here at nice −5 and renices by name |
| 4 | Net namespace for `ip`, `--unshare-net --cap-add CAP_NET_ADMIN` | 10 of 10 identical. Fresh box: only `lo`, already `UP`. After `ip link add eth0 address 02:00:00:00:00:0a type dummy; ip addr add 192.0.2.10/24 dev eth0; ip link set eth0 up`: `ip -br addr` → `eth0 UNKNOWN 192.0.2.10/24 fe80::ff:fe00:a/64`; `ip route` → `192.0.2.0/24 dev eth0 proto kernel scope link src 192.0.2.10`; `hostname` → `drillbox` | **Works.** A dummy link reads `state UNKNOWN` and `NOARP`, where a real NIC reads `state UP`: the lesson says so |
| 5 | bash DEBUG-trap recorder for step frames | 5 of 5 identical. One frame per top-level command, *before* it runs: `@@ 5	chmod 640 notes.txt` then the listing with `-rw-r--r--`; the next frame shows `-rw-r-----`. A `for` header is recorded once per pass, like gdb's one-line `for` | **Works**, but the wall clock leaked: `drwxr-xr-x 2 root root 40 23:33 proj` (A2) |
| 5b | Pinning file times | `find /work -newermt 2026-01-02 -exec touch -h -d '2026-01-01 09:00' {} +` before `ls` → `drwxr-xr-x 2 root root 60 Jan  1 09:00 proj` | **Fixes A2** for mtimes. `ctime` cannot be set, so full `stat` output is never an answer |
| 5c | fish in the box | `fish -c 'set n 3; echo "fish $n"'` → `fish 3`; a `fish_preexec` handler never fired under `-c` | fish runs, but has **no step hook** outside an interactive session (A5) |
| 6 | Pipe against terminal | Piped, `ls` prints one name per line. Under `script -qec 'stty cols 40; ls'`: `alpha  epsilon	iota	theta` in three rows, lines ending `\r\n`. 3 of 3 identical | Answers come from a **pty, 80 columns** (A4) |
| 6b | fish's `ls` against bash's, on a terminal, `fish --no-config` | fish: `d/  f*` in colour; bash: `d  f` | Same command, different screen (A5) |
| 7 | Speed | 50 box runs in 0.544 s | About 11 ms a run: run everything twice at no real cost |
| 8 | What the box cannot run | `systemctl status` → `System has not been booted with systemd as init system (PID 1). Can't operate.`; `pacman -Q` with no config → `error: config file /etc/pacman.conf could not be read` | A6 |
| 9 | What the box *can* prove for admin tools | `pacman --config pacman.conf --dbpath /work/db -Q` on a two-package fake database → `hello 1.0-1` / `libdemo 2.1-3`; `-Qe` → `hello 1.0-1`; `-Qdt` → nothing, exit 1. `systemd-analyze verify` (with `--dir /run`) → `/work/u/demo.service:5: Failed to parse Restart=bogus, ignoring: Invalid argument`. `visudo -c -f s` → `s:2:14: syntax error` and a caret under `NOPASSWD` | A6: config checkers and a fake package database run |
| 10 | Samba's config parser | `smbclient -s smb.conf -d 3 -L 127.0.0.1 -N` → `WARNING: Ignoring invalid value 'SMB2 # refuse SMB1' for parameter 'client min protocol'`, 3 of 3 identical | The audit's A1 trap becomes a proven card |

---

## Part A — findings, ranked

### A1 · DESIGN RISK (high): bubblewrap alone gives the box one user

An unprivileged `bwrap` maps one id, so every file shows one owner. A drill on
`chown`, groups and the setgid share needs at least `root`, `ada`, `lin` and a
`share` group (spike 1).

**Fix:** `unshare --user --map-root-user --map-auto` outside, `bwrap` inside,
with a fixed `/etc/passwd` and `/etc/group` bound read-only. Setup runs as root
in the box; the card's commands run as `ada` through `setpriv --reuid 1000
--regid 1000 --init-groups`, which also drops the leaked `65534(nogroup)` (spike
1b). An item that needs root says `as_root=True`. This is the smallest fix: one
wrapper line and two four-line files. On a machine without a subordinate-id
range, the checker stops with `no /etc/subuid range for this user` — it never
runs the item in a one-user box.

### A2 · DESIGN RISK (high): the wall clock leaks into `ls -l`

Spike 5 recorded `proj` at `23:33`: the box's clock is the host's. An answer
with a time in it changes every minute, so the second run of the verifier
fails, or worse, both runs fall in one minute and a stale time ships.

**Fix:** before each top-level command, the box pins every path under `/work`
and `/home` newer than 2 Jan 2026 to `2026-01-01 09:00` (spike 5b), with
`TZ=UTC` and `--time-style='+%b %e %H:%M'` taught once in r01. An item that
teaches `ls -t` sets its own times with `touch -d`. Guard: the checker refuses
any output that contains today's date in `Mon DD`, `YYYY-MM-DD` or `DD/MM`
form, or the current `HH:MM`, and runs every item twice, at least one second
apart. `stat` is allowed only with a `-c` format that leaves out `%x %y %z %w`.

### A3 · DESIGN RISK (medium): a host daemon moves `ps` flags

`ananicy-cpp` renices processes by name. Without a fix, 1 run in 20 and then 1
in 30 printed a different `STAT` (`S<`, `SN`, `S`). A `ps -ef` also prints
`STIME` and `TIME`, which are clocks.

**Fix:** `ps` answers use `-o` with `pid,ppid,user,s,comm,args` only; 30 of 30
runs were identical (spike 3). The checker refuses an `out` item whose `ps`
asks for `stat`, `ni`, `pri`, `time`, `stime`, `etime`, `%cpu`, `%mem`, `rss`,
`vsz`, or uses `aux` or `-f`. A lesson may *describe* those columns; it shows
them only in a cell marked `<!-- no-check -->` with no output cell.

### A4 · DESIGN RISK (medium): a pipe is not a terminal

`ls` prints columns on a terminal and one name per line into a pipe (spike 6).
You read the drill to predict your terminal.

**Fix:** every command runs under `script -qec`, after `stty cols 80 rows 24`.
The checker turns `\r\n` into `\n` and keeps tabs, which the page shows at
`tab-size: 8`. `TERM` stays unset, so GNU tools print no colour.

### A5 · INCONSISTENCY (medium): your shell is fish, and fish prints differently

On a terminal, `ls` in fish prints `d/  f*` in colour; bash prints `d  f`
(spike 6b, `fish --no-config`, so this is fish's built-in `ls` function, not
your config). fish has no hook that fires before each command outside an
interactive session (spike 5c), so it cannot drive the step recorder. Arch's
scripts, the guide's panels and every `#!/bin/bash` are bash.

**Fix:** decision 1. The default teaches bash and adds an **In your fish** tip
box wherever fish shows or writes something else: `ls` indicators, `set x 5`
for `x=5`, `$status` for `$?`, `set -x` for `export`. No new CSS: `.tip`
exists in `shell.html`.

### A6 · MODEL GAP (high): about a third of the sources cannot run in a box

The box has no systemd as PID 1, no network, no setuid and no real package
database (spike 8). That rules out live `systemctl`, `journalctl`, `pacman -S`
and `-Syu`, `yay`, `sudo`, `ufw`, `hostnamectl`, `smbd` and `nmbd`, and every
client connection to a share. Four guide sections are mostly that kind of
work — installing, packages, services, and hardening and access — and they hold
5,181 of its 12,195 words.

What the box *can* run (spike 9 and 10): `pacman -Q`, `-Qe`, `-Qdt` and `-Qi`
against a fake local database; `systemd-analyze verify` on a unit file;
`visudo -c -f` on a sudoers file; `smbclient -s` as a parser for `smb.conf`;
`bash -n` on a script.

**Fix:** a field `unproven="<reason>"`, as the Java drill's JavaFX flag. The
page prints "not run here: <reason>" on the card. An `unproven` item shows no
output text and cannot be an `out` card (build error). Its claim is a rule or a
choice of command, made as an `mcq` or a `code` card. Every config file a
lesson writes passes its checker in the box. Lessons describe what `systemctl
status` and `journalctl` print in words; they never paste a sample.

### A7 · DESIGN RISK (medium): the box's disk is tmpfs, yours is btrfs

A tmpfs directory shows 40 bytes plus 20 per entry and 0 blocks (spike 2); ext4
shows 4096; btrfs shows a size that grows with the names in it. A `total`
line and `ls -s` count tmpfs pages.

**Fix:** r06's lesson says so in the sentence that shows the first directory
size, and names all three. No card asks for a directory's size or a `total`
line. The checker refuses an `out` item whose answer holds a `total` line.

### A8 · DESIGN RISK (high): the host must not reach a public repo

`CS/` pushes to a public remote. The box can read `/usr` (your package set),
`uname -r` prints your kernel, and your notes name real machines.

**Fix:** the box always gets `--unshare-net`, `--unshare-uts --hostname
drillbox`, `--clearenv` and `HOME=/home/ada`. Content uses only names made for
the drill — users `ada` and `lin`, group `share`, host `drillbox`, share
`notes` — and RFC 5737 documentation addresses (`192.0.2.0/24`,
`198.51.100.0/24`). The guide's own example names (`alice`, `bob`, `carol`,
`archbox`, `192.168.1.x`) are not reused. The checker refuses any output or
content file that contains this machine's host name, login name, `/home/<login>`,
kernel release, or any address `ip -4 addr` lists here; it reads those values
at run time and never writes them anywhere. An `out` item may not list `/usr`,
`/etc` outside the box's own files, or `/proc` beyond the box's processes.

### A9 · DESIGN RISK (medium): two lanes, one page

`assemble()` numbers rounds from position and refuses a gap (`round 2 has id
'r03'`). With odd rounds in one lane and even in the other, r04 can be done
before r03.

**Fix:** `drill-linux/content.py` loads `rounds/r01.py`, `r02.py`, … in order
and stops at the first missing file; it lists the rounds held back. A lane
checks its round alone with `verify_drill.py --course linux --content
--round=rNN`, which loads that one file and needs no page. The page is built
under `flock`, so two lanes never write `linux-drill.html` at once. No engine
function changes for this.

### A10 · DESIGN RISK (high): another plan is mid-flight in the same files

`PLAN-c-drill-exam.md` says "B5 next", and `git status` shows uncommitted edits
to `build_drill.py`, `verify_drill.py` and `shell.html`. W3 edits the first two.

**Fix:** W3 works in a scratch copy of `build/`, keeps the project's `build/`
from its start as `$S/base`, and ships with `git merge-file` per shared file,
as `PLAN-c-drill-batches.md` D1 does. It ships only when no other window is
shipping. Guard: `c-drill.html` and `java-drill.html` rebuilt after W3's change
are byte-identical to their rebuild just before it.

### A11 · MODEL GAP (low): the audit's two bugs are the best traps in the sources

The audit proved that GNU `chmod 755` on a 2770 directory leaves 2755, and that
Samba reads `# note` after a value as part of the value. Both are mistakes a
careful reader makes. **Fix:** each becomes a proven card — r07 and r15. The
sheets themselves stay unfixed; that waits for your yes (Out of scope).

---

## Decisions at Gate 1 — defaults chosen, override any

| # | Decision | Default | Why |
|---|---|---|---|
| 1 | Shell the drill teaches | **bash, with an "In your fish" tip box wherever fish differs** | Your scripts, Arch's scripts and every `#!` line are bash; the step recorder needs bash's DEBUG trap (A5). fish instead: every card in fish syntax, no step frames, and r04 teaches scripting that does not carry to a `#!/bin/bash` file. |
| 2 | Machine plates | **Later. Now: step frames as proven text cells** | The plate kit is C-shaped (`machines.py`, gdb tools in `plate_tools`). A step cell is a `<pre class="code" data-steps>` the checker runs under the recorder and compares, as it compares an output cell — no build change. Plates now: a Linux machine language and kit first, about the size of `PLAN-c-drill-machines.md`. |
| 3 | File location | **`CS/linux-drill.html`** | Built by the same script as the other two, one launcher card in `index.html`. `learn/linux/` instead: the CS build writes into a folder another repo tracks. |
| 4 | Palette | **Porcelain and petrol light, Nostromo dark** | Light from `md/designs.md`'s twelve: paper `#eef4f2`, accent `#006b68`, white on it 6.36:1, accent on paper 5.71:1. Dark built the Monolith way from `life/Themes/nostromo.txt`: page `#000000`, text `#D4F5C8` (17.69:1), action `#4FBF50` with black text (8.90:1). Phosphor green on a black terminal; neither drill uses green. Light only, like Java: decision 4b. |
| 5 | Samba proof | **`smbclient -s` as the parser, installed now** | Spike 10 proves it reads `smb.conf` as `smbd` does. `testparm` needs `pacman -S samba`, a change to your system: your call. |
| 6 | r18, installing Arch | **Include, last** | It is how your machine was made, but it is all `unproven` except partition tables, which `sfdisk` can write into an image file (W3 spikes this). Cut it and the drill ends at troubleshooting, 17 rounds. |

---

## Global constraints

- One file, `linux-drill.html`, opens from `file://`. Zero network requests (asserted). No build step to *use* it.
- Storage: one key, `studyTools.ldrill.v1`, `SCHEMA_VERSION = 1`. The page reads and writes only keys starting `studyTools.ldrill.v1`. It never touches `studyTools.cdrill.v1` or `studyTools.jdrill.v1` (asserted with sentinels).
- `c-drill.html` and `java-drill.html` rebuilt after W3 are byte-identical to their rebuild before W3 (A10).
- Both themes, through the existing `palette_dark` hook (decision 4); the dark plan's contrast pass runs on this page too.
- Fonts embedded as `data:` URIs, as both drills do. No `alert()`, `confirm()`, `@keyframes` for state.
- **Every output is a box run.** No output text in a card, an explanation or a lesson that the box did not print, twice, identically (A2). Config files shown in a lesson pass their checker in the box.
- **The box:** `unshare --map-auto` + `bwrap`, minimal root, fixed `passwd` and `group`, `--unshare-pid --unshare-net --unshare-uts`, `--clearenv`, `TZ=UTC`, `LC_ALL=C`, a pty 80 columns wide, commands as `ada` in `/home/ada`, file times pinned (A1–A4, A8).
- Names and addresses only from A8's list. No name, host or address from your notes.
- Lessons in my own words. The guide and cheatsheet are your notes; their panels are models for what to teach, not text to paste.
- Python: `from __future__ import annotations`, type hints, a docstring that says what the output means.
- No emoji in code, content or docs. No commits.

---

## Part B — the build

### File map

| Path | Holds | Written by |
|---|---|---|
| `build/build_drill.py` | Gains the `linux` row in `COURSES`; `tool_versions("linux")`; Linux `from` strings and the `unproven` reason in `authored` | W3 |
| `build/verify_drill.py` | Gains `--course linux`, `--round=rNN`, `SENTINELS["linux"]`, and the dispatch to `drill_linux.check` | W3 |
| `build/drill_linux.py` | New. The box, the runner, the recorder, the leak and clock guards, `check()` | W3 |
| `build/drill-linux/box/passwd`, `box/group`, `box/rec.sh` | The box's fixed files and the step recorder | W3 |
| `build/drill-linux/content.py` | The loader: `ROUNDS` from `rounds/rNN.py` in order, stopping at a gap | W3 |
| `build/drill/palette-linux.css`, `palette-linux-dark.css` | Decision 4's tokens | W3 |
| `build/drill-linux/rounds/rNN.py` | One round: `ROUND = dict(id, title, src, mins, items)` and `FIXTURES` | W4 odd, W5 even |
| `build/drill-linux/learn/rNN.html` | The round's lesson | same lane |
| `build/drill-linux/why/rNN.html` | One `<section data-id="rNN.slug">` per item | same lane |
| `build/build_index.py`, `index.html`, `README.md`, `../../md/STATE-projects.md` | Launcher card and docs | W6 |
| `linux-drill.html` | The output | build |

A lane writes only the three files that carry its round number. Nothing else
in `build/` changes after W3.

### Rounds

Source: **G** = `arch-samba-guide.html` § name; **C** = cheatsheet section;
**A** = the audit. "Box" says what the box can run for that round.

| Round | Title | Source | Box | Lane | Cards, estimate |
|---|---|---|---|---|---|
| r01 | The shell, the prompt and the file tree | G § What Arch is (layout); beyond the sources | full | W4 | 14 |
| r02 | Files: make, copy, move, remove, globs | beyond the sources | full | W5 | 14 |
| r03 | Reading text: `cat`, `head`, `tail`, `wc`, `grep`, pipes, redirection, exit status | beyond the sources; G uses each | full | W4 | 16 |
| r04 | Shell scripts: variables, quoting, `if`, `for`, `$?` | beyond the sources | full, step frames | W5 | 14 |
| r05 | Users and groups: `id`, `/etc/passwd`, `/etc/group` | G § Users, passwords, and group membership; C § USERS, GROUPS & SUDO | full; `useradd` into a writable `/etc` copy (W3 spikes) | W4 | 14 |
| r06 | Reading `ls -l` and octal modes | G § Reading ls -l, The octal shorthand | full | W5 | 16 |
| r07 | `chmod`, `chown`, the special bits and `umask` | G § The special bits, and umask; Changing permissions; A2 | full, step frames | W4 | 16 |
| r08 | `sudo` and root | G § sudo; C § USERS, GROUPS & SUDO | `visudo -c` only | W5 | 10 |
| r09 | Processes and signals: `ps`, `&`, `jobs`, `kill`, PID 1 | beyond the sources; G § systemd uses them | full (A3) | W4 | 12 |
| r10 | Packages: `pacman` and the AUR | G § Package management; C § PACMAN, YAY / AUR | fake database `-Q` only | W5 | 16 |
| r11 | Services: units, `systemctl`, overrides | G § Services with systemd; C § SYSTEMCTL | `systemd-analyze verify` only | W4 | 14 |
| r12 | Logs: `journalctl` | G § Reading logs with journalctl; C § JOURNALCTL | none: all `unproven` | W5 | 10 |
| r13 | Networking: addresses, routes, names, ports | G § Networking basics; C § NETWORKING | net namespace (spike 4) | W4 | 14 |
| r14 | The firewall | G § Step 7; C § FIREWALL; A8 | `nft` in a net namespace, if W3's spike passes; else `unproven` | W5 | 10 |
| r15 | Samba I: build a share | G § Samba, Steps 1–5; C § SAMBA — SETUP, smb.conf REFERENCE; A1 | directory and parser | W4 | 16 |
| r16 | Samba II: start, open, connect, harden | G § Steps 6–7, Hardening & cross-platform access; C § SAMBA — CLIENTS, DAY-TO-DAY | parser only | W5 | 14 |
| r17 | Troubleshooting and the mental model | G § Troubleshooting, The mental model; C § SAMBA — TROUBLESHOOTING | parser and permissions | W4 | 12 |
| r18 | Installing Arch | G § Installing Arch from scratch; C § INSTALL (LIVE ISO) | `sfdisk` on an image, if W3's spike passes | W5 | 10 |

About **244 cards**, an estimate; the C drill planned 206 and shipped 281.
Mix where the box runs fully: about half `out`, a quarter `mcq`, a quarter
`code`. Where it does not (r08, r10–r12, r14, r16, r18): `mcq` and `code`
first, and each `unproven` reason printed on its card. The daily cap stays 25.

### Item schema — what changes from the C drill

Fields are the C drill's (`PLAN-c-drill.md § B2`). Linux adds:

| Field | Meaning |
|---|---|
| `code` | bash commands, run as `ada` in `/home/ada` under a pty |
| `fx` | A name in the round's `FIXTURES`: shell text run as root before the item, to build its files and users |
| `as_root` | Run the item's commands as root in the box |
| `net` | Add `CAP_NET_ADMIN` and the fixed `eth0`: `02:00:00:00:00:0a`, `192.0.2.10/24` |
| `unproven` | The reason the box cannot run it. The card prints "not run here: <reason>". Never on an `out` item |
| `proof.kind = "prints"` | The box's output contains `text` |
| `proof.kind = "exit"` | The command exits with `status` |
| `proof.kind = "refuses"` | A checker (`visudo -c`, `systemd-analyze verify`, `smbclient -s`, `bash -n`) prints `text` |
| `src`, `err` | Refused, as for Java |

A lesson's cells within one `<h3>` idea run in **one** box, in order, so a
`mkdir` in one cell is there for the `ls` in the next. Each idea starts from a
fresh box. A `<pre class="code" data-steps>` cell runs under the recorder, and
its output cell holds the frames.

### B1 · Engine entry — W3

**Files:** scratch copy of `build/`; then `build_drill.py`, `verify_drill.py`,
`drill/palette-linux*.css`, `drill-linux/content.py`.

- [x] **Step 1 — scratch and guard.** `S=<scratchpad>; mkdir -p $S/cs $S/base && cp -r build $S/cs/ && cp -r build $S/base/ && cp c-drill.html java-drill.html $S/cs/`. In `$S/cs`: `python3 build/build_drill.py && python3 build/build_drill.py --course java && cp c-drill.html before-c.html && cp java-drill.html before-java.html`.
- [x] **Step 2 — the row.**

```python
    "linux": dict(dir=HERE / "drill-linux", out=CS / "linux-drill.html", lang="Linux", banner="LINUX DRILL",
                  key="studyTools.ldrill.v1", slug="linux-drill",
                  palette=(HERE / "drill" / "palette-linux.css"), palette_dark=(HERE / "drill" / "palette-linux-dark.css")),
```

- [x] **Step 3 — tools and `from`.** `tool_versions("linux")` returns `bash`, `coreutils`, `util-linux`, `iproute2`, `procps-ng`, `bubblewrap` versions. `authored` for Linux: `"Run in a sandbox under bash {bash}, coreutils {coreutils}: prints this"` (`out`); `"Model answer run in the sandbox against a test"` (`code`); `"The claim was checked by running it in the sandbox"` (`mcq` with proof); `"Not run here: {reason}"` for `unproven`. `src` or `err` raises `BuildError`. Every existing branch keyed on `course == "java"` stays as it is.
- [x] **Step 4 — the loader**, `drill-linux/content.py`, about 20 lines: `ROUNDS` in order from `rounds/r01.py` on, stopping at the first gap; `HELD` lists any round file after the gap.
- [x] **Step 5 — run the guard.** In `$S/cs`: rebuild both, `cmp c-drill.html before-c.html && cmp java-drill.html before-java.html` → no output.

### B2 · The box and the checker, test first — W3

**Files:** `build/drill_linux.py`, `build/drill-linux/box/*`, `verify_drill.py`.

**Produces:** `drill_linux.run(script, *, as_root=False, net=False, fx="", steps=False) -> Run`
(`out`, `status`); `drill_linux.check(data, rounds, cells) -> tuple[list[str], str]`,
the same shape as `drill_java.check`; `drill_linux.check_round(rid)`.

- [x] **Step 1 — the box.** The spike's wrapper, plus: `--unshare-net` always;
  `--size 8388608 --tmpfs /home/ada`; `setpriv` to `ada` unless `as_root`;
  `script -qec` with `stty cols 80 rows 24`; the clock pin from A2 before each
  command (the recorder's DEBUG trap does it); `renice -n 0` before `unshare`.
  Two runs per item; refuse if they differ.
- [x] **Step 2 — the guards**, each with a failing test item first:
  - clock: an item `touch x; ls -l --full-time` without the pin → `FAIL r01.clock: output holds today's date`
  - leak: an item `uname -r` → `FAIL r01.leak: output holds this machine's kernel release`
  - `ps`: an item `ps -ef` → `FAIL r01.ps: ps column STIME is a clock (A3)`
  - `total`: an item `ls -l` on a full directory → `FAIL r01.total: a total line is tmpfs-only (A7)`
  - `unproven` on an `out` item → build error
  Remove each test item once it fails as stated.
- [x] **Step 3 — four W3 spikes** the rounds depend on, each quoted in this file under *What shipped differently*: `useradd -m lin2` against a writable copy of `/etc` (r05); `nft list ruleset` after adding a rule in a net namespace (r14); `sfdisk` writing a GPT into a 64 MiB image file with a fixed `label-id` (r18); `setpriv` to `ada`, then `chown lin x` → `Operation not permitted` (r07). A spike that fails turns its round's box column to `unproven`, and the lane learns it from this file.
- [x] **Step 4 — dispatch.** `verify_drill.py --course linux --content` → `drill_linux.check`; `--round=rNN` → `check_round`; `SENTINELS["linux"] = ("studyTools.cdrill.v1", "studyTools.jdrill.v1")`.

### B3 · Skeleton — W3

- [x] **Step 1** — `rounds/r01.py` with three stub items, one per kind, one deliberately wrong; `learn/r01.html` with one idea and one cell pair; `why/r01.html`.
- [x] **Step 2 — run.** `python3 build/verify_drill.py --course linux --content` → FAIL naming the wrong stub. Fix it → PASS with counts: `out N/N, code N/N, proofs k of m mcq, lesson cells N ok, K skipped, unproven U, step cells S`.
- [x] **Step 3** — `python3 build/build_drill.py --course linux && python3 build/verify_drill.py --course linux --page` → PASS: 0 console errors, 0 network requests, three cards each due tomorrow, both other drills' keys unchanged.
- [x] **Step 4 — look.** Screenshots at 1920 and 390 px, light and dark. The heading reads "Linux drill"; paper `#eef4f2`; dark page `#000000`. `grep -cE "gcc|clang|javac|cdrill|jdrill" linux-drill.html` prints `0`.
- [x] **Step 5 — ship** (A10): back up `c-drill.html` and `java-drill.html`; `git merge-file` each shared file against `$S/base`; rebuild all three in `CS/`; the four C and Java verifier runs and the two Linux runs → `PASS: 0 failures`, six times. The two C/Java page runs go to the `test-runner` agent.

### B4 · A round — W4 and W5, one round per session

Run from `academics/CS`. `rNN` is the session's round.

- [ ] **1 · Read** the round's source sections (table above) and this file's *What shipped differently* for W3's spikes. List what to teach, in order, and the traps.
- [ ] **2 · Lesson** in `learn/rNN.html`, in the C drill's conventions: a `lesson-map`, an `<h3>` per idea, a code cell and an output cell for each claim about output, a `details.check` question after each idea, an **In your fish** `.tip` where fish differs (decision 1), and the box's difference from your machine stated where an output shows it (A7).
- [ ] **3 · Items** in `rounds/rNN.py`, to the round's estimate; fixtures in its `FIXTURES`. Names and addresses from A8 only.
- [ ] **4 · Explanations** in `why/rNN.html`: **The idea**, **Step by step**, **Common wrong answer**.
- [ ] **5 · Check the round alone.** `python3 build/verify_drill.py --course linux --content --round=rNN` → `PASS: 0 failures`.
- [ ] **6 · Ship.** `cp -p linux-drill.html linux-drill.backup-$(date +%Y%m%d-%H%M%S).html`; then `flock /tmp/linux-drill.lock sh -c 'python3 build/build_drill.py --course linux && python3 build/verify_drill.py --course linux --page'` → `PASS: 0 failures`. If the loader holds the round back (A9), say so in the session's last line; it appears when the round before it ships.

**Done when** step 6 passes and the round's date is in the batch table's *Done* column.

### B5 · Docs and Gate 2 — W6

- [ ] Launcher: an `ldrill` entry beside `cdrill` at `build_index.py:55`, the same per-slug handling at lines 314, 330, 444 and 450, and its total in `verify_pages.py`; rebuild; the only difference in `index.html` is the new card.
- [ ] README: the drills table gains Linux; build and verify commands with `--course linux`; "things most drill apps get wrong" entries for A2 (the clock), A4 (pipe against terminal) and A6 (what a sandbox cannot run); the storage key under *Data and privacy*; the last-run numbers.
- [ ] `STATE-projects.md`: the `academics/CS` row names `linux-drill`.
- [ ] Gate 2, every box below, each with its output quoted in *What shipped differently*.

### Batches

| Window | Job | Starts when | Rounds | Model, effort | Done |
|---|---|---|---|---|---|
| W3 | B1–B3: engine entry, box and checker, skeleton | Gate 1 approved, and no other window ships `build_drill.py`, `verify_drill.py` or `shell.html` (A10) | r01 stub | Opus 5.5, high | 2026-12-12 |
| W4 | B4, lane A, one round per session | W3 ships | r01, r03, r05, r07, r09, r11, r13, r15, r17 | Sonnet 5.5, high | r01 2026-12-12, r03 2026-12-12, r05 2026-12-12, r07 2026-12-12, r09 2026-12-13, r11 to r17 2026-12-13 (the 10-round page failure was a stale build, closed by L0; see *W3 and lanes, 2026-12-13*) |
| W5 | B4, lane B, one round per session, beside W4 | W3 ships | r02, r04, r06, r08, r10, r12, r14, r16, r18 | Sonnet 5.5, high | r02 2026-12-12, r04 2026-12-12, r06 2026-12-12, r08 2026-12-12, r10 2026-12-13, r12 to r18 2026-12-13 (same closing) |
| W6 | B5: docs and Gate 2 | W4 and W5 both report their last round shipped | — | Sonnet 5.5, medium; verifier runs on the `test-runner` agent (Haiku) | 2026-12-13 (this file's Gate 2 checklist) |

W4 and W5 never edit the same file: each writes only `rounds/rNN.py`,
`learn/rNN.html` and `why/rNN.html` for its own rounds, and builds the page
under one lock. If a lane finds it needs an engine change, it stops and says
so; the change goes back to a W3 session.

---

## What shipped differently — W3, 2026-12-12

W3 ran B1 to B3 in `$S/cs`, a copy of `build/`, and merged into `CS/` with
`git merge-file` (both shared files merged with exit 0; nobody had changed
`build/` since the copy). Backups: `c-drill.backup-20261212-051027.html`,
`java-drill.backup-20261212-051027.html`, `build/build_drill.backup-20261212-052408.py`,
`build/verify_drill.backup-20261212-052408.py`.

**The guard held.** `c-drill.html` and `java-drill.html` rebuilt after the
merge are byte-identical to their backups (`cmp` printed nothing, in `$S/cs` at
B1 step 5 and again in `CS/` at the ship).

**Tool versions the cards name:** bash 5.3.20, coreutils 9.12, util-linux
2.42.4, iproute2 7.3.0, procps-ng 4.0.7, bubblewrap 0.13.1.

### The four spikes (B2 step 3) — all four pass, so no round turns `unproven`

Each ran in the box twice, both runs identical.

| Spike | Round | What the box printed |
|---|---|---|
| `useradd -m lin2` as root | r05 | `/etc/passwd:lin2:x:1002:1002::/home/lin2:/bin/bash`, `/etc/group:lin2:x:1002:`, `drwx------ 2 lin2 lin2 40 Jan  1  2026 /home/lin2`; after `usermod -aG share lin2`, `id lin2` → `uid=1002(lin2) gid=1002(lin2) groups=1002(lin2),1100(share)`. The first try, with only `passwd` and `group`, gave `Creating mailbox file: No such file or directory`, no user group and a 755 home: the box now carries `shadow`, `gshadow`, a `mail` group and an eight-line `login.defs` |
| `nft` in a net namespace, as root with `net` | r14 | After `add table inet filter`, a chain with `policy drop` and `tcp dport 445 accept`: `nft list ruleset` prints the table with `type filter hook input priority filter; policy drop;` and `tcp dport 445 accept` |
| `sfdisk` GPT into a 64 MiB image | r18 | With `label-id: 01234567-89AB-CDEF-0123-456789ABCDEF` and a fixed `uuid=` per partition: `Disk identifier: 01234567-89AB-CDEF-0123-456789ABCDEF`, `disk.img1 2048 34815 32768 16M EFI System`, `disk.img2 34816 129023 94208 46M Linux filesystem` |
| `chown lin x` as ada | r07 | `chown: changing ownership of 'x': Operation not permitted`, status 1 |

### Where the build differs from Part B

- **The pin keys on the box's start, not on 2 Jan 2026.** `init.sh` writes `/run/t0`, dated 5 seconds before the box starts; before each command every path under `/`, `/home`, `/tmp`, `/etc`, `/root`, `/srv` and `/var` newer than `t0` is set to `2026-01-01 09:00`. So `touch -d '2026-03-04 05:06' f` in a fixture or a card survives, at any 2026 date. The root side does the pinning, through a FIFO the card's shell writes to: ada cannot set the time on a file another user owns, and a share directory is that case.
- **Plain `ls -l` prints the year, not the time:** `-rw-r--r-- 1 ada ada 0 Jan  1  2026 a.txt`, because the pinned date is over six months old. `--time-style='+%b %e %H:%M'` prints `Jan  1 09:00`. Lanes choose per round; r01 says which the drill uses.
- **Every `ls -l` of a directory prints a `total` line, and the checker refuses it (A7).** Use `ls -ld name…` or a single file.
- **Colour is stripped.** iproute2 7.3.0 colours `ip -br addr` on a pty with `TERM` unset; the checker removes SGR colour codes before it compares. Text is unchanged.
- **The clock guard also checks UTC and the day number.** At 05:00 IST the box's UTC date is the day before, and `useradd` writes today's day since 1970 (20798) into `/etc/shadow`. Both are refused. The current-minute check skips `09:00`, the pinned time.
- **`ps` needs `-o`, with `pid,ppid,user,s,comm,args` only.** Plain `ps` prints `TIME`; `-f` prints `STIME`; BSD `u` prints `START`. Each is refused with its column named.
- **A8 in code:** an argument under `/usr` or `/proc` (except `/proc/self`, `/proc/$$`, `/proc/<pid>`) is refused, and so is an `ls -l` line for `usr` or `proc`. `stat` needs `-c` with no `%x %y %z %w`.
- **Box files:** `box/init.sh` (the root side) is new beside `passwd`, `group` and `rec.sh`, with `shadow`, `gshadow` and `login.defs`. `/home/ada` and `/home/lin` are 700; `/srv` and `/var/spool/mail` exist.
- **Lessons:** a `<!-- box: root net fx=NAME -->` comment in an idea sets how that idea's box starts (default: ada, no net, no fixture). A code cell with no output cell runs, for its effect only. A cell after `<!-- no-check -->` does not run, and may not have an output cell.
- **Step frames:** before each command, `@@ <line><TAB><command>`, then `ls -lA` of the current directory without its `total` line; after the cell's last command, `@@ end` and the listing again. A `for` header is a frame on every pass, and so is each command in the body. Line numbers count from the cell's first line.
- **`FIXTURES` is kept per round,** `{rid: {name: shell}}`, so two lanes can both name one `base`. A fixture runs as root in `/home/ada`.
- **`verify_drill.py` page check, two generalisations, C and Java unchanged:** the font survey visits `r04` and `r08` only where they exist, and the idea-link check takes the first card of each kind when no round from `r03` on has one. Both were hard failures on a one-round page. `palette_pairs` takes a pair list: Linux dark is held to the 11 page pairs (nearest: action as text on panel, 7.59:1).
- **B3 step 4's grep prints `1`, not `0`:** the hit is `gcc` inside the base64 of an embedded font. With `data:` URIs removed it prints `0`.
- **Run on:** `superpowers:executing-plans` is not installed in W3's session, so W3 followed this file directly; the `test-runner` agent is not loadable here either, so the verifier runs went to a general-purpose agent on Haiku with the test-runner's brief.

### Results

- Guard tests (B2 step 2), with the guards switched off, reached the answer comparison only; with them on: `FAIL r01.clock: output holds today's date`, `FAIL r01.leak: output holds this machine's kernel release`, `FAIL r01.ps: ps column STIME is a clock (A3)`, `FAIL r01.total: a total line is tmpfs-only (A7)`, and `build refused: r01.unproven-out: an unproven item cannot be an output card`. All five removed.
- B3 step 2, the wrong stub: `FAIL r01.pwd: the box printed '/home/ada\n' the page says '/home'`. Fixed: `content: out 1/1, code 1/1, proofs 1 of 1 mcq, lesson cells 3 ok, 0 skipped, unproven 0, step cells 1; every run twice, 1 s apart` / `PASS: 0 failures`.
- B3 step 3, in `$S/cs`: `page: 0 console errors, 0 network requests` / `PASS: 0 failures`.
- B3 step 4: title `Linux Drill`, heading `Linux drill`, body `rgb(238, 244, 242)` light and `rgb(0, 0, 0)` dark, at 1920 and 390.
- B3 step 5, the six runs in `CS/` after the merge, each `PASS: 0 failures` with no `FAIL` line:

| Run | Summary line |
|---|---|
| C `--content` | `content: 151 out cards on gcc + clang + sanitizers, 56 code answers, 45 of 61 authored mcq carry a proof, 13 error transcripts, 170 lesson cells run, 0 marked no-check, 14 lesson code blocks shown without an output (not run)` |
| C `--page` | `page: 0 console errors, 0 network requests` |
| Java `--content` | `content: out 168, code 45, proofs 77 of 83 mcq, lesson cells 211 run, 0 skipped (no-check), unproven 0 (no JavaFX SDK); 501 checks under javac 17.0.21.1, 501 of them read from ~/.cache/java-drill` |
| Java `--page` | `page: 0 console errors, 0 network requests` |
| Linux `--content` | `content: out 1/1, code 1/1, proofs 1 of 1 mcq, lesson cells 3 ok, 0 skipped, unproven 0, step cells 1; every run twice, 1 s apart` (run again after `drill_linux.py` moved its renice from `preexec_fn` to a shell wrapper: same line) |
| Linux `--page` | `page: 0 console errors, 0 network requests` |

### W4, r05 — open engine item for a W3 session

**The A8 guard refuses `useradd -s /usr/bin/nologin`.** `code_faults` refuses
every argument under `/usr`, including a shell path that `useradd` only writes
into `/etc/passwd`. r05 works round it: the lesson's `useradd -M -s
/usr/bin/nologin smb1` cell is `no-check`, and `r05.samba-account` has no
proof, so the round shows 2 of 4 mcq with a proof where 3 were written. The
fix is an exemption for the argument after `-s` or `--shell`; then that proof
and that cell can return. r05's round check: `content: out 8/8, code 3/3,
proofs 2 of 4 mcq, lesson cells 31 ok, 2 skipped, unproven 0, step cells 0` /
`PASS: 0 failures`. Page: `wrote linux-drill.html: 5 rounds, 80 cards` /
`page: 0 console errors, 0 network requests` / `PASS: 0 failures`.

### W3, 2026-12-12 — the r05 engine item, closed

**`code_faults` now skips the argument after `-s` or `--shell` of `useradd`
and `usermod`, and nothing else.** It is one condition in the A8 loop of
`build/drill_linux.py`; no other engine file changed. `--shell=/usr/...` needed
no exemption, because the guard never matched a word that starts with `--`.
Backup: `build/drill_linux.backup-20261212-214903.py`.

- **Tests first.** `build/test_drill_linux.py` (stdlib `unittest`, no box). Before the fix: `Ran 4 tests` / `FAILED (failures=2)`, with `['/usr/bin/nologin is a host directory (A8)'] != []` for `useradd -M -s /usr/bin/nologin smb1` and `usermod -s /usr/bin/nologin lin`. After: `Ran 4 tests` / `OK`. The refusals hold: `ls /usr`, `cat /usr/lib/os-release`, `ln -s /usr/lib/os-release x`, `ls -s /usr`, `chsh -s /usr/bin/nologin lin`, a `-d /usr/x` beside the `-s`, and a `cat /usr/...` after the `useradd` on one line.
- **r05 restored.** The lesson's `useradd -M -s /usr/bin/nologin smb1` cell is checked again, merged with the `-M` cell that stood in for it: it prints `smb1:x:1003:1003::/home/smb1:/usr/bin/nologin` and the `ls` refusal. `r05.samba-account` has a `prints` proof that runs the same three commands. The one no-check cell left is `passwd lin2`, which reads a keyboard.
- **Round check:** `content: out 8/8, code 3/3, proofs 3 of 4 mcq, lesson cells 31 ok, 1 skipped, unproven 0, step cells 0; every run twice, 1 s apart` / `PASS: 0 failures`.
- **Ship (B4 step 6):** backup `linux-drill.backup-20261212-215009.html`; under the lock, `wrote linux-drill.html: 6 rounds, 96 cards (21 code, 26 mcq, 49 out; 0 reused), 517,784 bytes` / `page: 0 console errors, 0 network requests` / `PASS: 0 failures`.
- **Verifier, on a general-purpose agent on Haiku** (the `test-runner` agent is not loadable here): `--content` → `content: out 49/49, code 21/21, proofs 22 of 26 mcq, lesson cells 186 ok, 2 skipped, unproven 0, step cells 1; every run twice, 1 s apart` / `PASS: 0 failures`; `--page` → `page: 0 console errors, 0 network requests` / `PASS: 0 failures`. W6's interim run read 21 of 26 proofs and 3 skipped; the difference is this item.

### W4, r07 — shipped 2026-12-12, and one open loader item for a W3 session

**r07 needed no engine change.** 17 cards against an estimate of 16: 9 `out`, 4 `mcq` (3 with a proof), 4 `code`; a nine-idea lesson with one step cell. One card has no proof on purpose: `r07.setuid-meaning`. The box starts every program with no new privileges, so a setuid bit shows in a mode but never takes effect, and the lesson says so where it shows the bit. The box's `/tmp` is a plain `755` directory, so the sticky cards use `/srv/drop`, made `1777` by a fixture. A11's trap is two cards, `r07.numeric-keeps-setgid` and `r07.clear-setgid`. The box also proved that `chmod 0755` keeps a directory's setgid bit; only five digits, `00755`, clear it.

- **Round check (B4 step 5), on a general-purpose agent on Haiku:** `content: out 9/9, code 4/4, proofs 3 of 4 mcq, lesson cells 39 ok, 0 skipped, unproven 0, step cells 1; every run twice, 1 s apart` / `PASS: 0 failures`.
- **Ship (B4 step 6), same agent type:** the first try, at 22:22, printed `build refused: r08: no lesson at build/drill-linux/learn/r08.html`, and the page was not written. W5 had written `rounds/r08.py` 34 s earlier and had not yet written its lesson. After W5 shipped r08 at 22:24: backup `linux-drill.backup-20261212-222558.html`; under the lock, `wrote linux-drill.html: 8 rounds, 126 cards (28 code, 34 mcq, 64 out; 0 reused), 589,116 bytes` / `page: 0 console errors, 0 network requests` / `PASS: 0 failures`. All 17 `r07.*` ids are in the page. An earlier backup from the failed try, `linux-drill.backup-20261212-222203.html`, is also on disk.

**Open for W3 until the orchestrator took over the builds (see *W3 and lanes, 2026-12-13*): the loader takes a round file before the round is whole.** `drill-linux/content.py` adds every `rounds/rNN.py` up to the first gap. A lane writes its round file first and its lesson minutes later, so for those minutes the other lane's build is refused (A9 meant to prevent exactly this). The smallest fix is in the loader alone: stop at the first round that lacks `learn/rNN.html` or `why/rNN.html` as well as at a missing round file, and list it in `HELD`. W4 did not make the change and waited for W5 instead.

### W4, r09 — shipped 2026-12-13 (its page item is closed: see *W3 and lanes, 2026-12-13*)

**r09 needed no engine change.** 15 cards against an estimate of 12: 8 `out`, 4 `mcq` (3 with a proof), 3 `code`; a ten-idea lesson, no step cell. `r09.pid1-arch` has no proof on purpose: the box's PID 1 is `bwrap`, and the card asks about your machine. No card prints a PID; the lesson shows the box's PIDs and says they are the box's.

What the box taught the round, each found by a spike before it went in:

- **`ps` listing every process with the `s` column is not stable.** The box's `script` row printed `R` on one run and `S` on the next. Lessons list every process without `s`; cards read `s` only for one named PID.
- **`ps -eo ...` is refused as "ps without -o":** the guard does not read a `-o` joined to another flag. The round writes `ps -e -o ...`. No change asked for.
- **bash prints `Killed` with a PID at whichever command it notices a KILLed job.** `r09.kill-hard` first ran `kill -9` outside its `{ ...; } 2>/dev/null`, and the round check printed `FAIL r09.kill-hard: two runs printed different things`. With the kill inside the braces, it and five other timing-sensitive cells printed one output in 12 of 12 runs each.
- **A script's `&` jobs ignore INT,** so a card that waits on a job sent INT hangs the box until its 30 s limit (`no answer in 30 s`). That became the card `r09.int-bg`.
- **Two patterns hang the box; the cause was not found.** `set -m` in a cell after an earlier cell of the same idea ran and reaped a job (each cell alone passes); and `bash -c "trap '' TERM; while :; do sleep 0.1; done" &`, then `kill -9 %1` and `wait %1`. The lesson gives job control its own idea, so it starts in a fresh box, and the round uses neither pattern.

- **Round check (B4 step 5), on a general-purpose agent on Haiku:** `content: out 8/8, code 3/3, proofs 3 of 4 mcq, lesson cells 26 ok, 0 skipped, unproven 0, step cells 0; every run twice, 1 s apart` / `PASS: 0 failures`.
- **Ship (B4 step 6), same agent type:** backup `linux-drill.backup-20261213-014431.html`; under the lock, `wrote linux-drill.html: 10 rounds, 157 cards (35 code, 43 mcq, 79 out; 0 reused), 679,146 bytes` / `page: 0 console errors, 0 network requests` / **`FAIL: 2 failures`**: `FAIL ideas: 1920px r01 learn: 'Back up', hit area 62 x 44.8px: covered by nothing`, and the same line for `'Restore'`. All 15 `r09.*` ids are in the page.

**Closed 2026-12-13 by L0 (the page check fails once the page holds 10 rounds).** The hit-area check came into `verify_drill.py` with the C exam work, whose files were last written at 23:53 on 2026-12-12. W4 rebuilt the page in three scratch copies of `build/` holding r01 to r08, r01 to r09 and r01 to r10. 8 rounds: `ideas: none in this course; 38 hit areas of 44px or more, none overlapping` / `PASS: 0 failures`. 9 rounds: `40 hit areas` / `PASS: 0 failures`. 10 rounds: the two `FAIL` lines above. So r09 passes, and the tenth round, W5's r10, trips the check by the count of rounds, not by its content. "Covered by nothing" means `elementFromPoint` found no element at a test point, which happens when the point lies outside the window; the footer buttons' hit area may now reach past the page's end at 1920 px. That reason is a guess: W4 did not open the page. The fix belongs in `shell.html` or in `HIT_AREAS`, both W3's files. `linux-drill.html` stays as built, with 10 rounds.

### W5, r10 — shipped 2026-12-13, with more proven than the plan expected (its engine item is closed: see *W3 and lanes, 2026-12-13*)

**The box runs real pacman, not only `-Q`.** The Rounds table gave r10 "fake database `-Q` only". A local repository with `Server = file:///srv/repo` needs no network, so `-Sy`, `-S`, `-Syu`, `-R`, `-Rns`, `-U`, `-Sc`, `-Qu`, `-Ss` and `-Si` all run, and so do `vercmp` and `makepkg` as ada. The fixture builds the packages with `bsdtar` and indexes them with `repo-add`. Two claims are proven that a sheet can only state: `-Sy` then `-S newtool` leaves `hello` printing `error while loading shared libraries: libdemo.so.2`, and `-Su` repairs it; an edited `/etc/hello.conf` survives `-Syu` beside a `.pacnew`. Only the keyring card is `unproven` (no network, no keyring). No engine change. 16 cards against an estimate of 16: 7 `out`, 5 `mcq` (4 with a proof), 4 `code`; a nine-idea lesson.

Three things the fixture and the lesson work round, each written into `rounds/r10.py`'s docstring:

- **The host's alpm hooks.** pacman always reads the hook folder under the host's `/usr`. In the box the first transaction stopped with `error: unable to run hook 05-snap-pac-pre.hook: could not satisfy dependencies`. A hook of the same name in `HookDir` wins, and a link to `/dev/null` disables it, so the fixture links one per host hook, by a glob it never prints. No card may list `/etc/pacman.d/hooks`: the names there are the host's.
- **`Install Date` is the wall clock.** The fixtures set `%INSTALLDATE%` to 2026-01-01 09:00 in the local database. A package that a card installs itself is never shown with `-Qi`.
- **`-Sy` saw no newer list** until the repository's database was dated after the pin: the `newer` fixture sets it to 2026-02-01, and the box's copy is pinned to 2026-01-01.

**Closed 2026-12-13 by L0 (pacman writes `ESC[?25l` and `ESC[?25h`, hide and show the cursor, to a terminal).** `drill_linux.ANSI` strips SGR colour codes only, so `pacman -Q` on the pty prints `\x1b[?25lhello 1.0-1\nlibdemo 2.1-3\n\x1b[?25h`, and no lesson output can match it. `TERM=dumb`, `--color never` and `NoProgressBar` in `pacman.conf` do not stop it; a pipe does. r10 works round it: every pacman command whose output a card or a cell shows ends in a pipe or a redirect, and idea 1 says why, with "leave the `| cat` off on your machine". The smallest fix is one alternative in the regex, `\x1b\[\?25[lh]`: both codes are invisible on a terminal, as colour is. Then the `| cat` cells in `learn/r10.html` (ideas 1 to 4) can lose the pipe. `prints` proofs are not affected; they test a substring.

- **Round check (B4 step 5), on a general-purpose agent on Haiku:** `content: out 7/7, code 4/4, proofs 4 of 5 mcq, lesson cells 38 ok, 2 skipped, unproven 1, step cells 0; every run twice, 1 s apart` / `PASS: 0 failures`.
- **Ship (B4 step 6), same agent type:** started after W4's `why/r09.html` appeared, so the loader took r10 whole. Backup `linux-drill.backup-20261213-014814.html`; under the lock, `wrote linux-drill.html: 10 rounds, 157 cards (35 code, 43 mcq, 79 out; 0 reused), 679,146 bytes` / `page: 0 console errors, 0 network requests` / **`FAIL: 2 failures`**, the two `FAIL ideas: 1920px r01 learn: 'Back up'` and `'Restore'` lines that *W4, r09* quotes. All 16 `r10.*` ids are in the page. `linux-drill.html` stays as built.
- **The failure follows the count of rounds, not r10's content.** W4 showed 9 rounds pass and 10 fail, with this r10 as the tenth. W5 rebuilt in a scratch copy of `build/` with a stand-in tenth round, r02's files with their ids renamed: `wrote linux-drill.html: 10 rounds, 158 cards` and the same two `FAIL ideas` lines. So the open item under *W4, r09* (`shell.html` or `HIT_AREAS`, W3's files) is the only thing between r10 and a passing page; nothing in r10 changes for it.

---

## W3 and lanes, 2026-12-13

**L0 closed the two open items; the lanes then wrote r11 to r18, and the page now holds all 18 rounds.** L0 was one more engine window. It changed `build/drill_linux.py` only: `ANSI` now strips pacman's cursor codes (`ESC[?25l`, `ESC[?25h`) as well as SGR colour, so the r10 `| cat` cells can lose their pipe. The page check that failed at 10 rounds (`FAIL ideas: 1920px r01 learn: 'Back up'`, hit area 62 x 44.8px) was a stale build with a sticky sidebar: a rebuild cleared it. `shell.html` did not change. The guess under *W4, r09* (the footer buttons reach past the page's end) was wrong; W4 had not opened the page.

**The orchestrator, not the lanes, built the page after each batch.** Two lanes that each rebuild `linux-drill.html` under one lock still meet a half-written round (A9, and the open loader item under *W4, r07*). The orchestrator waited for both lanes of a batch to report, then ran `build_drill.py --course linux` and the page check once. A lane's own check was `verify_drill.py --course linux --content --round=rNN`, which builds no page.

**Concurrent writers clashed in a shared scratchpad.** Two lanes that ran at once used one session scratchpad, and their working files met. The remedy is one scratch subfolder per lane. r17's docstring records a related race of its own: a `BASH_ENV` file read by two bash processes at the same time.

### r11 to r18, as built

Read from the build with `python3 build/verify_drill.py --course linux --content` (totals) and from `build/drill-linux/content.py` (per round). `unproven` is the tag on the card; no `out` card is unproven.

| Round | Cards | out / mcq / code | Unproven | What the box could not run |
|---|---|---|---|---|
| r11 Services | 14 | 6 / 5 / 3 | 3 mcq | no systemd in the box, so `systemctl` cards are unproven; `systemd-analyze verify` runs only as root |
| r12 Logs | 12 | 5 / 5 / 2 | 3 mcq, 1 code | a real binary journal, built with `systemd-journal-remote` from a text fixture; a relative `--since` reads the wall clock (A2) and `-f` never ends, so both are unproven |
| r13 Networking | 14 | 8 / 3 / 3 | 1 mcq | net namespace with a dummy `eth0` at 192.0.2.10, as root for `ip` changes and `ping`; a reboot and a network manager are not there |
| r14 Firewall | 10 | 4 / 3 / 3 | 2 mcq, 1 code | `nft` as root in a net namespace; `ufw` needs its own service and iptables, and the box has neither |
| r15 Samba I | 16 | 8 / 4 / 4 | 3 mcq | `smbclient -s` parses `[global]` only; no `smbd`, `testparm` or `smbpasswd` |
| r16 Samba II | 16 | 7 / 6 / 3 | 5 mcq, 1 code | same parser limit; no running `smbd`; the kernel refuses a CIFS mount |
| r17 Troubleshooting | 13 | 6 / 4 / 3 | 3 mcq | `setpriv` acts as another user; no `smbd` or `pdbedit` |
| r18 Installing Arch | 14 | 6 / 5 / 3 | 4 mcq, 1 code | sparse image files in `/home/ada` with `sfdisk`, `mkfs` and `blkid`, never a real device; no `arch-install-scripts`, no network, no UEFI |

Whole page: **18 rounds, 266 cards (59 code, 78 mcq, 129 out), 30 unproven** (r08 1, r10 1, r11 to r18 28). Content check: `content: out 129/129, code 55/59, proofs 46 of 78 mcq, lesson cells 419 ok, 30 skipped, unproven 30, step cells 2; every run twice, 1 s apart` / `PASS: 0 failures`. The 4 code cards without a run are 4 of the 30 unproven.

---

### Option markup, 2026-12-13 — a bug the verifier could not see

**74 options in three courses showed the word `<code>` on the page.** An option is plain text with backticks for code (`build/drill/content.py` docstring); `optHtml` in `shell.html` escapes every tag. The Linux writers typed `<code>x</code>` in 69 of 78 `mcq` cards, and the DS and Java rounds had 3 and 2. `verify_drill.py` checks answers and layout, not what an option's text shows, so every run passed. Fix at the shared layer: `authored()` in `build/build_drill.py` rewrites `<code>x</code>` in `opts` to backticks for every course and for the mock papers, which copy options from those items. `linux-drill.html`, `ds-drill.html` and `java-drill.html` were rebuilt; each now has 0 `&lt;code&gt;`. Checked after: `--course linux`, `--course ds` `--content` and `--page`, `--course java --page` and `verify_pages.py` all print `PASS: 0 failures` (432 of 432). Not run after: `--course c --content`, which the change cannot reach (the C rounds hold 0 such options). The rounds' source still holds the tags; a writer who types one gets the right page, not an error.

## Gate 2 checklist

Run 2026-12-13 by W6 (scratch files in the session scratchpad `l5w/`; the screenshot script is `l5w/shots.py`).

- [x] `c-drill.html` and `java-drill.html` rebuilt after W3 are byte-identical to their rebuild before it (W3, 2026-12-12)
- [ ] `verify_drill.py` passes for all three courses, `--content` and `--page`. **Partly run.** Passed: `--course linux --content` (`content: out 129/129, code 55/59, proofs 46 of 78 mcq, lesson cells 419 ok, 30 skipped, unproven 30, step cells 2; every run twice, 1 s apart` / `PASS: 0 failures`), `--course linux --page`, `--course c --page`, `--course ds --page` (each `page: 0 console errors, 0 network requests` / `PASS: 0 failures`), `--course java --content` (`501 checks under javac 17.0.21.1, 501 of them read from ~/.cache/java-drill` / `PASS: 0 failures`). Not run this session: `--course c --content`, `--course java --page`, `--course ds --content`
- [x] Every `out` answer and lesson output printed by the box, twice, identically; 0 outputs with today's date or time (the Linux `--content` line above, `out 129/129`, `PASS: 0 failures`; the clock guards are in the checker)
- [x] 0 host names, login names, home paths, kernel releases or host addresses in `build/drill-linux/` or `linux-drill.html`: 0 hits for host name, login, home path and kernel release; 0 for the machine's non-loopback addresses. The loopback addresses 127.0.0.1 and ::1 appear 69 times; they belong to the box's own `lo`, not to this machine
- [x] Every `unproven` item tagged on its card, and none of them an `out` item: 30 unproven items read from `build/drill-linux/rounds/*.py` through the loader (26 mcq and 4 code); 0 of them `out`; the build refuses an unproven `out` item
- [x] 0 console errors, 0 network requests, fresh and seeded profiles (`verify_drill.py --course linux --page`, and `shots.py`: `errors [] requests []`)
- [x] `studyTools.cdrill.v1` and `studyTools.jdrill.v1` unchanged after a full Linux run (the page check seeds them as sentinels and passed). `studyTools.dsdrill.v1` too: `shots.py` seeded all three at 6 widths and themes, and each was unchanged after a quiz session
- [x] 1920 / 1440 / 390 widths, light and dark; the dark plan's contrast pass at 0 failures (`contrast dark: 0 texts under their floor, Today and 18 Learn tabs`; screenshots of Today, a lesson, a quiz card, a code card and the sidebar with 18 rounds read; no sideways scroll at any of the six). The **separate failure below** was found in these screenshots
- [x] Empty state (`0 of 266 cards scheduled`), one card (`1 of 266 cards scheduled`, after answering one out card), and the full set with a 60-day simulated history (`verify_drill.py --page`, section 8, passed)
- [x] Backup / restore round-trip; CSV parses (`verify_drill.py --page`, section 5, passed)
- [x] No `alert()` / `confirm()` (0 hits in `linux-drill.html` and `build/drill-linux/`)

Other runs: `python3 build/test_drill_linux.py` printed `Ran 6 tests` / `OK`; `node build/drill/sched.test.js` printed `sched: all checks passed`; `python3 build/verify_pages.py` printed `432 of 432 page checks passed.`

**Failure, not fixed: 69 of the 78 mcq cards print literal `<code>...</code>` in their options.** `shell.html`'s `optHtml` escapes an option and turns backticks into `<code>`, so options written with `<code>` tags show as text: for example r03's `Sends <code>grep</code>'s standard output to <code>wc</code> as its standard input`. The rounds file is where the fix goes (backticks in `opts`), 69 items across r01 to r18, or `optHtml` takes the tag; both are outside W6's files. `verify_drill.py` does not catch it.

**Fixed by W6:** `verify_pages.py` expected seven totals in `index.html`; the DS drill's card made eight (`index.html declares seven totals` failed, 431 of 432). The count is eight now. `build_index.py`'s Linux card gained an `18 rounds` tag.

---

## Out of scope

- **Fixing the two sheets.** The audit's nine findings wait for your yes; this plan only turns A1 and A2 into cards.
- **Machine plates** (decision 2). A Linux machine language and kit are their own plan.
- **A live system in the box:** systemd as PID 1, a real package sync, `smbd`, or a VM. Each needs root or the network; A6's `unproven` tag is the honest answer.
- **A terminal in the page.** A `file://` page has no shell. Code cards are self-marked and say so.
- **fish scripting.** Under decision 1's default, fish gets tip boxes, not a round.
- **Mock papers.** There is no Linux paper to model one on.
- **The Java launcher card.** `build_index.py` has a `cdrill` entry and no `jdrill` one; that is the Java plan's B8, not this plan's.
- **Moving the C drill's content to `build/drill-c/`**, for the reason the Java plan gives.

---

## W6 — docs and Gate 2, 2026-12-12 (interim: 6 of 18 rounds shipped)

W6 ran with r01 to r06 shipped, before W4 and W5 reported their last round. Done: the `ldrill` launcher card (`build_index.py`, `index.html`, total 96 read from the content), the `verify_pages.py` check for that total, the README, and the `academics/CS` rows in `STATE-projects.md`. `verify_pages.py` expected six totals in `index.html`; the new card made seven, and the check failed until its count became seven.

| Run | Last lines |
|---|---|
| Linux `--content` | `content: out 49/49, code 21/21, proofs 21 of 26 mcq, lesson cells 186 ok, 3 skipped, unproven 0, step cells 1; every run twice, 1 s apart` / `PASS: 0 failures` |
| Linux `--page` | `page: 0 console errors, 0 network requests` / `PASS: 0 failures` |
| Java `--content` | `PASS: 0 failures` (501 checks under javac 17.0.21.1) |
| Java `--page` | `page: 0 console errors, 0 network requests` / `PASS: 0 failures` |
| C `--content` | `PASS: 0 failures` |
| C `--page` | **`FAIL: 266 failures`**: 4 on the Today page and 262 on the ideas sheets, all at 360 or 390 px, 136 px (390) or 166 px (360) of sideways scroll |
| `verify_pages.py` | `432 of 432 page checks passed.` |

**The C `--page` failure is not from W6.** `c-drill.html`, `build/drill/shell.html`, `build_drill.py` and `verify_drill.py` were last written at 19:04, before W6 touched anything, and carry the uncommitted C exam work (`PLAN-c-drill-exam.md`). It stays open for that plan. Until it passes, the Gate 2 line "all three courses pass" is not ticked.

Gate 2 boxes checked in W6: 0 hits in `build/drill-linux/` and `linux-drill.html` for this machine's host name, login, kernel release, home path and addresses (values read at run time); 0 `alert(` or `confirm(`; 0 `http` references. Not run: widths and themes by eye, the 60-day history, backup round-trip, CSV parse, sentinel keys after a full run.
