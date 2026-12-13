"""
ROUND r09 · Processes and signals: ps, &, jobs, kill, PID 1
Lane A (W4), PLAN-linux-drill.md B4. Beyond the sources: the guide's systemd
section names PID 1, daemons and "stop" and "restart", and teaches none of the
machinery under them. Round 11 (services) leans on this one.

  · FIXTURES   none: every card starts in an empty /home/ada as ada
  · ROUND      15 cards: 8 out, 4 mcq (3 with a proof), 3 code

No card prints a PID. The box's numbers are small and fixed (its own PID
namespace), yours are large and change every run, so a card asks for a
relation ("same", "1") or a state, never a number. ps answers use -o with
pid, ppid, user, s, comm and args only (A3), and no card lists every process
with the s column: the box's `script` row flips between R and S.

bash prints "Killed" with a PID when it reaps a job that KILL ended. A card
that kills with -9 reaps inside `{ ...; } 2>/dev/null`, so the answer holds no
PID. A script's background jobs ignore INT (r09.int-bg), so no card waits on
a job it sent INT; the box would hang until its 30 s limit.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
r09.pid1-arch has no proof: the box's PID 1 is bwrap, and the card asks about
your machine.
"""
from __future__ import annotations

FIXTURES: dict[str, str] = {}

EMPTY = "In an empty <code>/home/ada</code>, as ada, what does this print?"

ROUND = dict(id="r09", title="Processes and signals: ps, &, jobs, kill, PID 1",
             src="Beyond the sources; the guide's Services with systemd uses them",
             mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r09.child-ppid", t="out", q=EMPTY,
         code="echo \"$$\" > me\nbash -c 'echo \"$PPID\"' > parent\ncmp -s me parent && echo same || echo different",
         a="same"),
    dict(id="r09.term-status", t="out", q=EMPTY,
         code="sleep 100 &\nkill $!\nwait $!\necho $?", a="143"),
    dict(id="r09.kill-names", t="out", q=EMPTY,
         code="kill -l 2 9 15", a="INT\nKILL\nTERM"),
    dict(id="r09.not-yours", t="out",
         q="In the box, PID 1 belongs to root. In an empty <code>/home/ada</code>, as ada, what does this print?",
         code="cat > s.sh <<'EOF'\nkill 1\necho \"status $?\"\nEOF\nbash s.sh",
         a="s.sh: line 1: kill: (1) - Operation not permitted\nstatus 1"),
    dict(id="r09.stopped-state", t="out", q=EMPTY,
         code="sleep 100 &\nkill -STOP $!\nsleep 0.2\nps -o s=,comm= -p $!", a="T sleep"),
    dict(id="r09.trap-self", t="out", q=EMPTY,
         code="trap 'echo caught TERM' TERM\nkill $$\necho after", a="caught TERM\nafter"),
    dict(id="r09.orphan", t="out", q=EMPTY,
         code="bash -c 'sleep 100 & echo $! > pid'\nps -o ppid= -p \"$(cat pid)\" | tr -d ' '", a="1"),
    dict(id="r09.two-jobs", t="out", q=EMPTY,
         code="sleep 100 &\nsleep 200 &\njobs",
         a="[1]-  Running                    sleep 100 &\n[2]+  Running                    sleep 200 &"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r09.kill-9", t="mcq",
         q="A program is still running after <code>kill 4242</code>. Which command ends it, whatever the "
           "program does with signals?",
         opts=["<code>kill -9 4242</code>", "<code>kill -15 4242</code>", "<code>kill -STOP 4242</code>",
               "<code>kill -HUP 4242</code>"], a=0,
         proof=dict(kind="prints",
                    code="( trap '' TERM; exec sleep 100 ) &\nsleep 0.2\nkill $!\nsleep 0.2\n"
                         "kill -0 $! && echo alive\n{ kill -9 $!; wait $!; } 2>/dev/null\necho \"status $?\"",
                    text="alive\nstatus 137")),
    dict(id="r09.cont", t="mcq",
         q="<code>ps</code> shows a process in state <code>T</code>, stopped. Which signal lets it run again?",
         opts=["<code>CONT</code>", "<code>TERM</code>", "<code>HUP</code>", "<code>INT</code>"], a=0,
         proof=dict(kind="prints",
                    code="sleep 100 &\nkill -STOP $!\nsleep 0.2\nps -o s=,comm= -p $!\n"
                         "kill -CONT $!\nsleep 0.2\nps -o s=,comm= -p $!",
                    text="T sleep\nS sleep")),
    dict(id="r09.int-bg", t="mcq",
         q="A script runs <code>sleep 100 &amp;</code>, then <code>kill -INT $!</code>. What happens to the "
           "<code>sleep</code>?",
         opts=["Nothing: a script's background jobs ignore INT, so it keeps running",
               "It ends, and <code>wait $!</code> gives 130",
               "It stops, and <code>ps</code> shows it in state <code>T</code>",
               "<code>kill</code> refuses: only the keyboard may send INT"], a=0,
         proof=dict(kind="prints",
                    code="sleep 100 &\nkill -INT $!\nsleep 0.2\nps -o s=,comm= -p $!\n"
                         "{ kill -9 $!; wait $!; } 2>/dev/null",
                    text="S sleep")),
    dict(id="r09.pid1-arch", t="mcq",
         q="On your Arch machine, which program runs as PID 1?",
         opts=["systemd: the kernel starts it first, and it starts the services and takes in orphans",
               "The kernel itself", "Your login shell", "<code>bwrap</code>"], a=0),

    # ---- code ---------------------------------------------------------------
    dict(id="r09.pkill-name", t="code",
         q="Two <code>sleep</code> processes of yours are running. End every process named exactly "
           "<code>sleep</code> that you own, in one command, by name and not by number.",
         a="pkill -x sleep",
         test="sleep 100 &\nsleep 200 &\nsleep 0.2\n{a}\nwait\npgrep -c sleep", expect="0"),
    dict(id="r09.kill-hard", t="code",
         q="The background job whose PID is in <code>$!</code> ignores TERM. End it in one command.",
         a="kill -9 $!",
         test="( trap '' TERM; exec sleep 100 ) &\nsleep 0.2\n{\n{a}\nwait $!\n} 2>/dev/null\necho $?",
         expect="137"),
    dict(id="r09.ps-columns", t="code",
         q="List the processes on your terminal with four columns: PID, parent PID, state and command name.",
         a="ps -o pid,ppid,s,comm", test="{a} | head -1", expect="    PID    PPID S COMMAND"),
])
