"""
ROUND r06 · Reading ls -l and octal modes
Lane B (W5), PLAN-linux-drill.md B4. Source: G § Users, groups & permissions
(the opening), Reading ls -l, The octal shorthand. chmod in full, chown, the
special bits and umask are round 7; this round uses `chmod NNN` only to set a
mode it then reads.

  · FIXTURES   plan: ada's plan.txt, group share, mode 070 (owner gets nothing)
               srv: lin's /srv/notes.txt, mode 644
               share: /srv/share 750 and m.txt 640, both lin:share
               report: ada's report.txt, mode 640
               rootfile: root's root.txt, mode 644, in ada's home (lesson idea 5)
  · ROUND      16 cards: 8 out, 4 mcq (4 with a proof), 4 code

Every card runs as ada. No card asks for a directory's size or link count:
both are tmpfs numbers in the box, and btrfs prints others (A7). Directories
are read with `stat -c '%A ...'`, never with `ls -ld`, in a card.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

FIXTURES = {
    "plan": "printf 'agenda\\n' > plan.txt && chown ada:share plan.txt && chmod 070 plan.txt",
    "srv": "printf 'hello\\n' > /srv/notes.txt && chown lin:lin /srv/notes.txt && chmod 644 /srv/notes.txt",
    "share": "mkdir /srv/share && printf 'minutes\\n' > /srv/share/m.txt && chown -R lin:share /srv/share"
             " && chmod 750 /srv/share && chmod 640 /srv/share/m.txt",
    "report": "touch report.txt && chown ada:ada report.txt && chmod 640 report.txt",
    "rootfile": "touch root.txt",
}

EMPTY = "In an empty <code>/home/ada</code>, as ada, what does this print?"

ROUND = dict(id="r06", title="Reading ls -l and octal modes",
             src="Guide: Users, groups & permissions, Reading ls -l, The octal shorthand", mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r06.digits-to-string", t="out", q=EMPTY,
         code="touch f\nchmod 754 f\nls -l f",
         a="-rwxr-xr-- 1 ada ada 0 Jan  1  2026 f"),
    dict(id="r06.string-to-digits", t="out", fx="report",
         q="<code>ls -l report.txt</code> prints <code>-rw-r----- 1 ada ada 0 Jan  1  2026 report.txt</code>. "
           "What does this print?",
         code="stat -c %a report.txt", a="640"),
    dict(id="r06.owner-first", t="out", fx="plan",
         q="<code>ls -l plan.txt</code> prints <code>----rwx--- 1 ada share 7 Jan  1  2026 plan.txt</code>, "
           "and ada is in <code>share</code>. As ada, what does this print?",
         code="cat plan.txt", a="cat: plan.txt: Permission denied"),
    dict(id="r06.other-read", t="out", fx="srv",
         q="<code>ls -l /srv/notes.txt</code> prints <code>-rw-r--r-- 1 lin lin 6 Jan  1  2026 /srv/notes.txt</code>. "
           "As ada, what does this print?",
         code="cat /srv/notes.txt\ntouch /srv/notes.txt",
         a="hello\ntouch: cannot touch '/srv/notes.txt': Permission denied"),
    dict(id="r06.write-no-read", t="out", q=EMPTY,
         code="echo secret > f\nchmod 200 f\ncat f\necho more >> f\nchmod 600 f\ncat f",
         a="cat: f: Permission denied\nsecret\nmore"),
    dict(id="r06.dir-no-x", t="out", q=EMPTY,
         code="mkdir d\necho hi > d/a\nchmod 644 d\nls d\ncat d/a",
         a="a\ncat: d/a: Permission denied"),
    dict(id="r06.dir-no-r", t="out", q=EMPTY,
         code="mkdir d\necho hi > d/a\nchmod 100 d\nls d\ncat d/a",
         a="ls: cannot open directory 'd': Permission denied\nhi"),
    dict(id="r06.symlink", t="out", q=EMPTY,
         code="echo hi > notes.txt\nln -s notes.txt link\nls -l link",
         a="lrwxrwxrwx 1 ada ada 9 Jan  1  2026 link -> notes.txt"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r06.which-750", t="mcq", q="Which mode is <code>rwxr-x---</code>?",
         opts=["<code>750</code>", "<code>755</code>", "<code>570</code>", "<code>740</code>"], a=0,
         proof=dict(kind="prints", code="touch f\nchmod 750 f\nstat -c %A f", text="-rwxr-x---")),
    dict(id="r06.share-group", t="mcq",
         q="<code>/srv/share</code> is <code>drwxr-x--- lin share</code>, and <code>m.txt</code> in it is "
           "<code>-rw-r----- lin share</code>. ada is in <code>share</code>. What can ada do?",
         opts=["List the folder and read <code>m.txt</code>, but not add a file",
               "List the folder, read <code>m.txt</code> and add files",
               "Nothing: only lin, the owner, may use the folder",
               "Read <code>m.txt</code>, but not list the folder"], a=0,
         proof=dict(kind="prints", fx="share",
                    code="ls /srv/share\ncat /srv/share/m.txt\ntouch /srv/share/new.txt",
                    text="m.txt\nminutes\ntouch: cannot touch '/srv/share/new.txt': Permission denied")),
    dict(id="r06.script-needs-r", t="mcq",
         q="ada owns the bash script <code>s.sh</code>, mode <code>--wx--x--x</code> (311). Why does "
           "<code>./s.sh</code> stop with <code>Permission denied</code>?",
         opts=["bash has to read the file to run its lines, and the owner has no <code>r</code>",
               "The owner has no <code>x</code>",
               "A script runs only with mode 755",
               "Only root may run a file that has <code>w</code> and <code>x</code>"], a=0,
         proof=dict(kind="prints",
                    code="printf '#!/bin/bash\\necho ran\\n' > s.sh\nchmod 311 s.sh\n./s.sh\nchmod 711 s.sh\n./s.sh",
                    text="s.sh: Permission denied\nran")),
    dict(id="r06.delete-bit", t="mcq",
         q="Which bit decides whether you may delete a file?",
         opts=["<code>w</code> on the directory that holds it", "<code>w</code> on the file itself",
               "<code>x</code> on the file itself", "<code>r</code> on the directory that holds it"], a=0,
         proof=dict(kind="prints",
                    code="mkdir d\ntouch d/mine\nchmod 555 d\nrm -f d/mine\nchmod 755 d\n"
                         "chmod 444 d/mine\nrm -f d/mine && echo gone",
                    text="rm: cannot remove 'd/mine': Permission denied\ngone")),

    # ---- code ---------------------------------------------------------------
    dict(id="r06.print-octal", t="code", fx="report",
         q="Print the mode of <code>report.txt</code> as octal digits, and nothing else.",
         a="stat -c %a report.txt", test="{a}", expect="640"),
    dict(id="r06.private-dir", t="code",
         q="Make the directory <code>diary</code> and give it the mode that lets you list it, enter it and "
           "change it, and lets the group and everyone else do nothing.",
         a="mkdir diary\nchmod 700 diary", test="{a}\nstat -c '%a %A' diary", expect="700 drwx------"),
    dict(id="r06.script-mode", t="code",
         q="<code>run.sh</code> exists. Give it the usual mode for a script: you may read, change and run it; "
           "the group and everyone else may read and run it.",
         a="chmod 755 run.sh", test="touch run.sh\n{a}\nstat -c '%a %A' run.sh", expect="755 -rwxr-xr-x"),
    dict(id="r06.list-modes", t="code",
         q="For every file in the current directory, print one line: the octal mode, the mode string and the name.",
         a="stat -c '%a %A %n' *", test="touch a b\nchmod 600 a\nchmod 755 b\n{a}",
         expect="600 -rw------- a\n755 -rwxr-xr-x b"),
])
