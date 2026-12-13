"""
ROUND r11 · Services: units, systemctl, overrides
Lane A (W4), PLAN-linux-drill.md B4. Source: G § Services with systemd;
C § SYSTEMCTL.

  · FIXTURES   none: every card writes its own unit files in /home/ada
  · ROUND      14 cards: 6 out, 5 mcq (2 with a proof, 3 unproven), 3 code

**The box cannot run systemctl.** The box is not booted by systemd, so
systemctl prints "System has not been booted with systemd as init system
(PID 1). Can't operate." for every verb. start, stop, enable, mask, edit,
daemon-reload, status and is-active are therefore never shown running, and a
card that asks about one is an mcq marked unproven, with the reason printed
on it.

**What the box can run is systemd-analyze, as root.** As ada, verify stops
with "Failed to setup working directory: Permission denied" (the box's
bubblewrap), so every card here runs as root. `verify` parses a unit file
and its drop-in folder; `--root=DIR cat-config` prints a unit with its
drop-ins merged, which is what `systemctl cat` shows; `systemd-escape` and
`systemd-analyze calendar` and `timespan` are pure functions.

**verify's exit status is not "the unit is good".** It exits 1 for a unit it
refuses (no ExecStart, two ExecStart on a non-oneshot, Restart=always on a
oneshot, an unknown section) and 0 for a misspelled key or a bad value,
which it only warns about and ignores. Two cards rest on that.

**`systemd-analyze calendar` prints "Next elapse" from the wall clock,** so
a card shows only its first two lines (the original and normalized forms).

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

FIXTURES: dict[str, str] = {}

ROOT = "You are root, in <code>/home/ada</code>. "
NOSYS = "the box was not started by systemd, so systemctl has no manager to talk to"

ROUND = dict(id="r11", title="Services: units, systemctl, overrides",
             src="Guide: Services with systemd; cheatsheet: SYSTEMCTL",
             mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r11.two-exec", t="out", as_root=True,
         q=ROOT + "<code>d.service</code> is a plain service with two <code>ExecStart=</code> lines. "
           "What does this print?",
         code="cat > d.service <<'EOF'\n[Service]\nExecStart=/usr/bin/sleep 100\nExecStart=/usr/bin/sleep 200\nEOF\n"
              "systemd-analyze verify d.service\necho \"status $?\"",
         a="d.service: Service has more than one ExecStart= setting, which is only allowed for Type=oneshot "
           "services. Refusing.\nUnit d.service has a bad unit file setting.\nstatus 1"),
    dict(id="r11.typo-key", t="out", as_root=True,
         q=ROOT + "The unit below has one key misspelled, <code>Restrt</code>. What does this print?",
         code="cat > h.service <<'EOF'\n[Service]\nExecStart=/usr/bin/sleep 100\nRestrt=always\nEOF\n"
              "systemd-analyze verify h.service\necho \"status $?\"",
         a="/home/ada/h.service:3: Unknown key 'Restrt' in section [Service], ignoring.\nstatus 0"),
    dict(id="r11.oneshot-restart", t="out", as_root=True,
         q=ROOT + "A <code>oneshot</code> service runs a command once and ends. What does this print?",
         code="cat > e.service <<'EOF'\n[Service]\nType=oneshot\nExecStart=/usr/bin/sleep 1\nRestart=always\nEOF\n"
              "systemd-analyze verify e.service\necho \"status $?\"",
         a="e.service: Service has Restart= set to either always or on-success, which isn't allowed for "
           "Type=oneshot services. Refusing.\nUnit e.service has a bad unit file setting.\nstatus 1"),
    dict(id="r11.bad-section", t="out", as_root=True,
         q=ROOT + "The section name below has a letter missing: <code>[Servce]</code>. What does this print?",
         code="cat > f.service <<'EOF'\n[Servce]\nExecStart=/usr/bin/sleep 100\nEOF\n"
              "systemd-analyze verify f.service\necho \"status $?\"",
         a="/home/ada/f.service:1: Unknown section 'Servce'. Ignoring.\n"
           "f.service: Service has no ExecStart=, ExecStop=, or SuccessAction=. Refusing.\n"
           "Unit f.service has a bad unit file setting.\nstatus 1"),
    dict(id="r11.cat-merged", t="out", as_root=True,
         q=ROOT + "A package shipped <code>x.service</code> in <code>usr/lib/systemd/system</code>. You added a "
           "drop-in, <code>override.conf</code>, in <code>etc/systemd/system/x.service.d</code>. Both are under "
           "<code>/home/ada</code>, which stands for <code>/</code>. What does this print?",
         code="mkdir -p usr/lib/systemd/system etc/systemd/system/x.service.d\n"
              "printf '[Service]\\nExecStart=/usr/bin/sleep 100\\nRestart=no\\n' > usr/lib/systemd/system/x.service\n"
              "printf '[Service]\\nRestart=always\\n' > etc/systemd/system/x.service.d/override.conf\n"
              "systemd-analyze --root=/home/ada cat-config systemd/system/x.service",
         a="# /home/ada/usr/lib/systemd/system/x.service\n[Service]\nExecStart=/usr/bin/sleep 100\nRestart=no\n\n"
           "# /home/ada/etc/systemd/system/x.service.d/override.conf\n[Service]\nRestart=always"),
    dict(id="r11.calendar", t="out", as_root=True,
         q=ROOT + "<code>systemd-analyze calendar</code> reads a timer's <code>OnCalendar=</code> value. "
           "<code>head -2</code> keeps its first two lines. What does this print?",
         code="systemd-analyze calendar 'Mon *-*-* 03:00' | head -2",
         a="  Original form: Mon *-*-* 03:00\nNormalized form: Mon *-*-* 03:00:00"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r11.start-enable", t="mcq",
         q="You ran <code>sudo systemctl start smb</code>, and Samba works. After a reboot, is it running?",
         opts=["No: <code>start</code> runs it now, and only <code>enable</code> brings it back at boot",
               "Yes: systemd remembers every service that was running",
               "Yes, but only if the machine had no power cut",
               "No: <code>start</code> is undone by the next <code>systemctl daemon-reload</code>"], a=0,
         unproven=NOSYS),
    dict(id="r11.mask", t="mcq",
         q="<code>systemctl disable foo</code> was run, and later something else still started "
           "<code>foo.service</code>. Which command makes the unit impossible to start, by anything, until "
           "you undo it?",
         opts=["<code>systemctl mask foo</code>", "<code>systemctl stop foo</code>",
               "<code>systemctl disable --now foo</code>", "<code>systemctl daemon-reload</code>"], a=0,
         unproven=NOSYS),
    dict(id="r11.edit-where", t="mcq",
         q="<code>sudo systemctl edit smb</code> saves your change. Where, and why there?",
         opts=["In <code>/etc/systemd/system/smb.service.d/override.conf</code>: a package update rewrites "
               "<code>/usr/lib/systemd/system/smb.service</code> but leaves <code>/etc</code> alone",
               "In <code>/usr/lib/systemd/system/smb.service</code>: the packaged file is edited in place",
               "In <code>/etc/smb.conf</code>: it is Samba's own config file",
               "In <code>~/.config/systemd</code>: the change belongs to your login only"], a=0,
         unproven=NOSYS),
    dict(id="r11.warn-exit", t="mcq", as_root=True,
         q="<code>systemd-analyze verify h.service</code> prints <code>Unknown key 'Restrt' in section "
           "[Service], ignoring</code>. What is its exit status?",
         opts=["<code>0</code>: a misspelled key is ignored, so verify warns and still succeeds",
               "<code>1</code>: any message from verify means the unit is bad",
               "<code>2</code>: the unit loaded with a warning",
               "<code>127</code>: verify cannot find the key"], a=0,
         proof=dict(kind="exit", status=0, as_root=True,
                    code="printf '[Service]\\nExecStart=/usr/bin/sleep 100\\nRestrt=always\\n' > h.service\n"
                         "systemd-analyze verify h.service")),
    dict(id="r11.dropin-append", t="mcq", as_root=True,
         q="<code>x.service</code> has <code>ExecStart=/usr/bin/sleep 100</code>. Your drop-in has "
           "<code>[Service]</code> and <code>ExecStart=/usr/bin/sleep 5</code>, and nothing else. What does "
           "systemd make of the two?",
         opts=["It adds the drop-in's line to the list, finds two <code>ExecStart=</code> lines on a non-oneshot "
               "service, and refuses the unit",
               "The drop-in replaces the original line, as in most config files",
               "It runs both commands, one after the other",
               "It ignores the drop-in: only the packaged file may set <code>ExecStart=</code>"], a=0,
         proof=dict(kind="refuses", as_root=True, text="more than one ExecStart",
                    code="mkdir -p x.service.d\nprintf '[Service]\\nExecStart=/usr/bin/sleep 100\\n' > x.service\n"
                         "printf '[Service]\\nExecStart=/usr/bin/sleep 5\\n' > x.service.d/o.conf\n"
                         "systemd-analyze verify x.service")),

    # ---- code ---------------------------------------------------------------
    dict(id="r11.escape-path", t="code", as_root=True,
         q=ROOT + "A unit for a mount of <code>/srv/my-data</code> needs the path turned into a unit name. "
           "One command, no flags but the one for a path: print that name's escaped form.",
         a="systemd-escape --path /srv/my-data", test="{a}", expect="srv-my\\x2ddata"),
    dict(id="r11.verify-cmd", t="code", as_root=True,
         q=ROOT + "<code>d.service</code> is in the folder. Check it for mistakes without starting it: one "
           "command, naming the file.",
         a="systemd-analyze verify d.service",
         test="printf '[Service]\\nExecStart=/usr/bin/sleep 100\\nExecStart=/usr/bin/sleep 200\\n' > d.service\n"
              "{a}\necho \"status $?\"",
         expect="d.service: Service has more than one ExecStart= setting, which is only allowed for "
                "Type=oneshot services. Refusing.\nUnit d.service has a bad unit file setting.\nstatus 1"),
    dict(id="r11.reset-exec", t="code", as_root=True,
         q=ROOT + "<code>x.service</code> has <code>ExecStart=/usr/bin/sleep 100</code>. Its drop-in is "
           "<code>[Service]</code>, then one line of yours, then <code>ExecStart=/usr/bin/sleep 5</code>. "
           "Write your line, so that the new command replaces the old one.",
         a="ExecStart=",
         test="mkdir -p x.service.d\nprintf '[Service]\\nExecStart=/usr/bin/sleep 100\\n' > x.service\n"
              "cat > x.service.d/o.conf <<'EOF'\n[Service]\n{a}\nExecStart=/usr/bin/sleep 5\nEOF\n"
              "systemd-analyze verify x.service\necho \"status $?\"",
         expect="status 0"),
])
