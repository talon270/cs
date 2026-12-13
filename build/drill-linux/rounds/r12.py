"""
ROUND r12 · Logs: journalctl
Lane B (W5), PLAN-linux-drill.md B4. Source: G § Reading logs with journalctl;
C § JOURNALCTL.

  · FIXTURES   journal: /srv/box.journal (mode 644), a real journal file with six
                        entries in two boots, built from systemd's export format
                        by systemd-journal-remote. Boot a, 2026-01-01: smb
                        "Starting Samba" (info), smb "bind failed" (err), sshd
                        "Server listening" (info). Boot b, 2026-01-02: smb
                        "Started Samba" (info), smb "Disk almost full" (warning),
                        sshd "Failed password" (err). Every time is 09:00:SS
  · ROUND      10 cards: 5 out, 5 mcq (2 with a proof, 3 unproven), 0 code
               proven; plus 2 code (1 proven, 1 unproven). 12 in all

**The Rounds table expected no journal at all. The box has one anyway.** The box
runs no systemd, so there is no system journal and journalctl alone prints
nothing useful. But /usr holds systemd 262's tools: systemd-journal-remote turns
a text file of entries (the "export" format: FIELD=value lines, a blank line
between entries) into a real binary journal, and `journalctl --file` reads it.
So -u, -p, -b, -n, -r, -g, -o, --since/--until with absolute dates and
--list-boots all run on real journal code. The spike also ran --disk-usage
(8 MB for any file) and -o verbose and -o json; those print a cursor that the
file's random id changes, so no card and no cell uses them.

**What stays unproven, and why:** a relative time (`1 hour ago`, `yesterday`)
reads the wall clock; -f and -xe wait for a keyboard or a pager; -k needs
kernel messages; the groups that let a user read the system journal, and
Samba's own log files, are about a machine with systemd. Those are mcq and code
cards with the reason printed on them.

**Every card carries `--file /srv/box.journal --no-pager`.** The file is the
box's journal; on your machine you leave `--file` off. `--no-pager` is for pipes
and for the box's pty, and the lesson teaches it once.

**`-b` means "the newest boot in the file",** so with this journal -b is boot b
and -b -1 is boot a. The boot ids are fake (all a or all b); real ones are random
32-digit hex, and the lesson says so.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

FIXTURES = {
    "journal": r"""
mkdir -p /srv /tmp/jx
mk() {
printf '__REALTIME_TIMESTAMP=%s000000\n__MONOTONIC_TIMESTAMP=%s\n_BOOT_ID=%s\n_MACHINE_ID=22222222222222222222222222222222\n_HOSTNAME=drillbox\nPRIORITY=%s\nSYSLOG_IDENTIFIER=%s\n_SYSTEMD_UNIT=%s.service\nMESSAGE=%s\n\n' "$4" "$4" "$1" "$3" "$2" "$2" "$5"; }
A=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa; B=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
{
mk $A smb 6 1767258000 "Starting Samba"
mk $A smb 3 1767258020 "bind failed"
mk $A sshd 6 1767258040 "Server listening"
mk $B smb 6 1767344400 "Started Samba"
mk $B smb 4 1767344420 "Disk almost full"
mk $B sshd 3 1767344440 "Failed password"
} > /tmp/jx/in.txt
/usr/lib/systemd/systemd-journal-remote -o /srv/box.journal /tmp/jx/in.txt > /dev/null 2>&1
chmod 644 /srv/box.journal; rm -r /tmp/jx
""",
}

J = "journalctl --file /srv/box.journal --no-pager"
JOURNAL = ("The box's journal is the file <code>/srv/box.journal</code>, read with <code>--file</code>. It holds six "
           "entries from two boots. Boot a (2026-01-01): smb <code>Starting Samba</code> (info), smb "
           "<code>bind failed</code> (err), sshd <code>Server listening</code> (info). Boot b (2026-01-02): smb "
           "<code>Started Samba</code> (info), smb <code>Disk almost full</code> (warning), sshd "
           "<code>Failed password</code> (err). ")

ROUND = dict(id="r12", title="Logs: journalctl",
             src="Guide: Reading logs with journalctl; cheatsheet: JOURNALCTL", mins="20 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r12.unit-boots", t="out", fx="journal",
         q=JOURNAL + "As ada, what does this print?",
         code=f"{J} -u smb",
         a="Jan 01 09:00:00 drillbox smb: Starting Samba\nJan 01 09:00:20 drillbox smb: bind failed\n"
           "-- Boot bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb --\n"
           "Jan 02 09:00:00 drillbox smb: Started Samba\nJan 02 09:00:20 drillbox smb: Disk almost full"),
    dict(id="r12.last-two", t="out", fx="journal",
         q=JOURNAL + "As ada, what does this print?",
         code=f"{J} -n 2 -o cat",
         a="Disk almost full\nFailed password"),
    dict(id="r12.warning-up", t="out", fx="journal",
         q=JOURNAL + "As ada, what does this print?",
         code=f"{J} -p warning -o cat",
         a="bind failed\nDisk almost full\nFailed password"),
    dict(id="r12.window", t="out", fx="journal",
         q=JOURNAL + "As ada, what does this print?",
         code=f'{J} --since "2026-01-01 09:00:10" --until "2026-01-01 09:00:30"',
         a="Jan 01 09:00:20 drillbox smb: bind failed"),
    dict(id="r12.prev-boot", t="out", fx="journal",
         q=JOURNAL + "As ada, what does this print?",
         code=f"{J} -b -1 -o cat",
         a="Starting Samba\nbind failed\nServer listening"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r12.err-and-worse", t="mcq", fx="journal",
         q=JOURNAL + "What does <code>-p err</code> keep?",
         opts=["Entries of priority err and every more serious one (crit, alert, emerg)",
               "Only entries of priority err",
               "Entries of priority err and every less serious one (warning, notice, info, debug)",
               "Only entries whose message contains the word <code>err</code>"], a=0,
         proof=dict(kind="prints", code=f"{J} -p err -o cat", text="bind failed\nFailed password")),
    dict(id="r12.grep-case", t="mcq", fx="journal",
         q=JOURNAL + "You run <code>journalctl -g FAILED</code>. The messages hold <code>bind failed</code> and "
           "<code>Failed password</code>. What do you get?",
         opts=["Nothing: a pattern with a capital letter is case-sensitive, and neither message is in capitals",
               "Both entries: <code>-g</code> ignores case", "An error: <code>-g</code> takes lowercase only",
               "Only <code>Failed password</code>, because it starts with the capital F"], a=0,
         proof=dict(kind="prints", code=f"{J} -g FAILED -o cat | wc -l", text="0")),
    dict(id="r12.relative-since", t="mcq",
         q="It is 14:30. You run <code>journalctl --since \"1 hour ago\"</code>. Which entries does it print?",
         opts=["Those from 13:30 up to the newest", "Those from 13:00 to 14:00", "Those from 00:00 to 13:30",
               "Those from 13:30 to 14:30 only, even if newer ones exist"], a=0,
         unproven="a relative time reads the wall clock, so no output could be the same on two runs (A2); "
                  "the box proves absolute times only"),
    dict(id="r12.who-reads", t="mcq",
         q="On a fresh Arch machine, ada is in no extra group and runs <code>journalctl</code>. What does she see?",
         opts=["Only her own entries, with a note that others are hidden",
               "The whole system journal: it is world-readable",
               "Nothing and an error: only root may run it",
               "The whole journal, after sudo asks for her password"], a=0,
         unproven="the box has no system journal and no systemd-journal group: it reads a file that any user can open"),
    dict(id="r12.samba-where", t="mcq",
         q="A user says Samba refused his login. Where does smbd write which user was denied, and why?",
         opts=["In its own files in <code>/var/log/samba/</code>; the journal holds only start, stop and crash lines",
               "In <code>journalctl -u smb</code>, with the user's name on each line",
               "In <code>journalctl -p err -b</code>: a refusal is always an error",
               "In <code>/etc/samba/smb.conf</code>, in the line for the share"], a=0,
         unproven="the box has no Samba and no /var/log/samba; this card is about the guide's own rule for it"),

    # ---- code ---------------------------------------------------------------
    dict(id="r12.sshd-text", t="code", fx="journal",
         q=JOURNAL + "Print the message text of the sshd unit, from both boots, with no times or host names.",
         a=f"{J} -u sshd -o cat", test="{a}", expect="Server listening\nFailed password"),
    dict(id="r12.follow", t="code",
         q="Show the lines of the unit <code>smb</code> as they arrive, and keep waiting for more.",
         a="journalctl -u smb -f", test="{a}", expect="(no output is the same twice: it waits for new lines)",
         unproven="-f never ends, and the box's journal gets no new lines"),
])
