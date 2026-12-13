"""
ROUND r07 · chmod, chown, the special bits and umask
Lane A (W4), PLAN-linux-drill.md B4. Source: G § The special bits, and umask;
Changing permissions & ownership; the octal calculator's warning box; the
audit's A2 (a numeric chmod keeps a directory's setgid bit, A11 in the plan).
Reading a mode is round 6; this round changes modes, owners and groups.

  · FIXTURES   drop: /srv/drop, root's, mode 1777, holding lin's lin.txt
               report: /srv/report.txt, ada's, for the root chown card
  · ROUND      17 cards: 9 out, 4 mcq (3 with a proof), 4 code

The box starts with umask 0022, as Arch does; every card that leaves out the
"who" in chmod states it. The box runs every program with no new privileges,
so a setuid bit shows in a mode but never takes effect: no card runs a setuid
program, and r07.setuid-meaning has no proof. The box's /tmp is a plain 755
directory, so the sticky cards use /srv/drop, made 1777 by a fixture.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

FIXTURES = {
    "drop": "mkdir -m 1777 /srv/drop && touch /srv/drop/lin.txt && chown lin:lin /srv/drop/lin.txt",
    "report": "touch /srv/report.txt && chown ada:ada /srv/report.txt",
}

EMPTY = "In an empty <code>/home/ada</code>, as ada, what does this print?"
MASK = "The shell's umask is <code>0022</code>. In an empty <code>/home/ada</code>, as ada, what does this print?"

ROUND = dict(id="r07", title="chmod, chown, the special bits and umask",
             src="Guide: The special bits, and umask; Changing permissions & ownership; the audit's A2",
             mins="35 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r07.symbolic-add", t="out", q=EMPTY,
         code="touch f\nchmod 600 f\nchmod g+r,o+r f\nstat -c %A f", a="-rw-r--r--"),
    dict(id="r07.equals", t="out", q=EMPTY,
         code="touch f\nchmod 777 f\nchmod go=r f\nstat -c %A f", a="-rwxr--r--"),
    dict(id="r07.no-who", t="out", q=MASK,
         code="touch f\nchmod 666 f\nchmod -w f\nstat -c %A f",
         a="chmod: f: new permissions are r--rw-rw-, not r--r--r--\n-r--rw-rw-"),
    dict(id="r07.umask-002", t="out", q=EMPTY,
         code="umask 002\ntouch f\nmkdir d\nstat -c '%a %n' f d", a="664 f\n775 d"),
    dict(id="r07.umask-033", t="out", q=EMPTY,
         code="umask 033\ntouch f\nmkdir d\nstat -c '%a %n' f d", a="644 f\n744 d"),
    dict(id="r07.capital-s", t="out", q=EMPTY,
         code="touch f\nchmod 2644 f\nstat -c %A f", a="-rw-r-Sr--"),
    dict(id="r07.setgid-inherit", t="out",
         q="ada is in <code>share</code>. In an empty <code>/home/ada</code>, as ada, what does this print?",
         code="mkdir s\nchgrp share s\nchmod 2770 s\ntouch s/a\nstat -c '%A %G %n' s s/a",
         a="drwxrws--- share s\n-rw-r--r-- share s/a"),
    dict(id="r07.numeric-keeps-setgid", t="out", q=EMPTY,
         code="mkdir s\nchmod 2770 s\nchmod 755 s\nstat -c '%a %A' s", a="2755 drwxr-sr-x"),
    dict(id="r07.sticky-delete", t="out", fx="drop",
         q="<code>/srv/drop</code> is <code>drwxrwxrwt root root</code>, and <code>lin.txt</code> in it is "
           "<code>-rw-r--r-- lin lin</code>. As ada, what does this print?",
         code="rm -f /srv/drop/lin.txt",
         a="rm: cannot remove '/srv/drop/lin.txt': Operation not permitted"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r07.capital-x", t="mcq",
         q="A tree of folders and plain files should let the group read and write everything, and enter every "
           "folder, without making the plain files executable. Which command?",
         opts=["<code>chmod -R g+rwX docs</code>", "<code>chmod -R g+rwx docs</code>",
               "<code>chmod -R 770 docs</code>", "<code>chmod g+rwX docs</code>"], a=0,
         proof=dict(kind="prints",
                    code="mkdir -p docs/old\ntouch docs/a.txt docs/old/b.txt\nchmod -R g+rwX docs\n"
                         "stat -c '%A %n' docs docs/a.txt docs/old docs/old/b.txt",
                    text="drwxrwxr-x docs\n-rw-rw-r-- docs/a.txt\ndrwxrwxr-x docs/old\n-rw-rw-r-- docs/old/b.txt")),
    dict(id="r07.clear-setgid", t="mcq",
         q="The folder <code>s</code> is <code>2770</code>. Which command makes it <code>770</code>?",
         opts=["<code>chmod g-s s</code>", "<code>chmod 770 s</code>", "<code>chmod 0770 s</code>",
               "<code>chmod -R 770 s</code>"], a=0,
         proof=dict(kind="prints",
                    code="mkdir s\nchmod 2770 s\nchmod 770 s\nstat -c %a s\nchmod 0770 s\nstat -c %a s\n"
                         "chmod -R 770 s\nstat -c %a s\nchmod g-s s\nstat -c %a s",
                    text="2770\n2770\n2770\n770")),
    dict(id="r07.chgrp-member", t="mcq",
         q="ada owns <code>f</code> and is in the groups <code>ada</code> and <code>share</code>. "
           "Which of these works, run as ada?",
         opts=["<code>chgrp share f</code>", "<code>chown lin f</code>", "<code>chgrp lin f</code>",
               "<code>chown lin:share f</code>"], a=0,
         proof=dict(kind="prints",
                    code="touch f\nchown lin f\nchgrp lin f\nchown lin:share f\nchgrp share f\nstat -c '%U %G' f",
                    text="chown: changing ownership of 'f': Operation not permitted\n"
                         "chgrp: changing group of 'f': Operation not permitted\n"
                         "chown: changing ownership of 'f': Operation not permitted\nada share")),
    dict(id="r07.setuid-meaning", t="mcq",
         q="On Arch, <code>/usr/bin/passwd</code> is <code>-rwsr-xr-x root root</code>. What does the "
           "<code>s</code> do?",
         opts=["Whoever runs it, the program runs with its owner's rights, root's, so it can write "
               "<code>/etc/shadow</code>",
               "Only root may run it",
               "It marks the file as a symbolic link to a system program",
               "Other users may run it but not read it"], a=0),

    # ---- code ---------------------------------------------------------------
    dict(id="r07.owner-x", t="code",
         q="<code>run.sh</code> is <code>-rw-r-----</code>. Let yourself run it, and change no other bit.",
         a="chmod u+x run.sh", test="touch run.sh\nchmod 640 run.sh\n{a}\nstat -c %A run.sh",
         expect="-rwxr-----"),
    dict(id="r07.umask-private", t="code",
         q="Set this shell's mask so that every new file is <code>600</code> and every new directory "
           "<code>700</code>.",
         a="umask 077", test="{a}\ntouch f\nmkdir d\nstat -c '%a %n' f d", expect="600 f\n700 d"),
    dict(id="r07.make-share", t="code", as_root=True,
         q="As root: make the directory <code>/srv/team</code> in the group <code>share</code>, so that the "
           "owner and the group may do everything, everyone else nothing, and every new file inside "
           "joins <code>share</code>.",
         a="mkdir /srv/team\nchgrp share /srv/team\nchmod 2770 /srv/team",
         test="{a}\nstat -c '%a %A %U %G' /srv/team", expect="2770 drwxrws--- root share"),
    dict(id="r07.give-to-lin", t="code", as_root=True, fx="report",
         q="As root: <code>/srv/report.txt</code> belongs to ada. Give it to the user lin and the group "
           "<code>share</code>, in one command.",
         a="chown lin:share /srv/report.txt", test="{a}\nstat -c '%U %G' /srv/report.txt", expect="lin share"),
])
