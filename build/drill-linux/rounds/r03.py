"""
ROUND r03 · Reading text: cat, head, tail, wc, grep, pipes, redirection, exit status
Lane A (W4), PLAN-linux-drill.md B4. Beyond the sources: the guide uses each
tool (`ls ... | grep samba`, `tail -f` on Samba's logs, `testparm -s
2>/dev/null | grep -iE ...`, `genfstab >> fstab`) and teaches none of them.

  · FIXTURES   text: app.log (12 lines, one lower-case "error") and
               share.conf (an indented comment and a blank line, for the
               ^# trap), both owned by ada
  · ROUND      16 cards: 8 out, 4 mcq (3 with a proof), 4 code

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box
printed. Cards that need text make it with printf in their own code, so the
question shows every line the answer depends on.
"""
from __future__ import annotations

# Two files the lesson and the code cards read. The log's line 11 is lower
# case on purpose (grep -i); the conf's indented comment survives grep -v '^#'.
FIXTURES = {
    "text": "cat > app.log <<'EOF'\n"
            "INFO boot complete\n"
            "INFO mounted /srv\n"
            "WARN disk 81% full\n"
            "INFO user ada logged in\n"
            "ERROR share notes: access denied for lin\n"
            "INFO user lin logged in\n"
            "WARN disk 86% full\n"
            "ERROR share notes: access denied for lin\n"
            "INFO backup started\n"
            "INFO backup done\n"
            "error share notes: path not found\n"
            "INFO user ada logged out\n"
            "EOF\n"
            "cat > share.conf <<'EOF'\n"
            "# drill share, read by Samba in round 15\n"
            "[global]\n"
            "   workgroup = WORKGROUP\n"
            "   # only the documentation net\n"
            "   hosts allow = 192.0.2.\n"
            "\n"
            "[notes]\n"
            "   path = /srv/notes\n"
            "   read only = no\n"
            "EOF\n"
            "chown ada:ada app.log share.conf",
}

FIVE = "printf '%s\\n' one two three four five > f.txt"

ROUND = dict(id="r03", title="Reading text: cat, head, tail, wc, grep, pipes, redirection, exit status",
             src="Beyond the sources; the guide uses each", mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r03.nth-line", t="out", q="<code>f.txt</code> holds five lines: <code>one</code> to <code>five</code>. What does the last line print?",
         code=FIVE + "\nhead -n 4 f.txt | tail -n 2", a="three\nfour"),
    dict(id="r03.wc-bytes", t="out", q="In an empty directory, what does this print?",
         code="echo hi > hi.txt\nwc -c hi.txt", a="3 hi.txt"),
    dict(id="r03.wc-stdin", t="out", q="<code>f.txt</code> holds five lines. What does the last line print?",
         code=FIVE + "\nwc -l < f.txt", a="5"),
    dict(id="r03.overwrite", t="out", q="In an empty directory, what does this print?",
         code="echo one > list.txt\necho two > list.txt\necho three >> list.txt\ncat list.txt", a="two\nthree"),
    dict(id="r03.same-file", t="out", q="<code>f.txt</code> holds five lines. What does the last line print?",
         code=FIVE + "\ncat f.txt > f.txt\nwc -l f.txt", a="0 f.txt"),
    dict(id="r03.anchor", t="out",
         q="<code>s.conf</code> holds three lines. What does the last line print?",
         code="printf '%s\\n' '# top' 'path = /srv/notes' '   # indented' > s.conf\ngrep -v '^#' s.conf",
         a="path = /srv/notes\n   # indented"),
    dict(id="r03.stderr-screen", t="out",
         q="In an empty directory, what appears on the screen? (<code>cat</code> is a separate line.)",
         code="touch a.txt\nls a.txt nope > out.txt\ncat out.txt",
         a="ls: cannot access 'nope': No such file or directory\na.txt"),
    dict(id="r03.status-twice", t="out", q="What does this print?",
         code="ls nope 2>/dev/null\necho $?\necho $?", a="2\n0"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r03.pipe", t="mcq", q="In <code>grep ERROR app.log | wc -l</code>, what does <code>|</code> do?",
         opts=["Sends <code>grep</code>'s standard output to <code>wc</code> as its standard input",
               "Runs <code>wc -l</code> only if <code>grep</code> found a match",
               "Writes <code>grep</code>'s output into a file called <code>wc</code>",
               "Sends <code>grep</code>'s error messages to <code>wc</code>"], a=0,
         proof=dict(kind="prints", code="grep ERROR app.log | wc -l", fx="text", text="2")),
    dict(id="r03.dev-null", t="mcq",
         q="<code>ls a.txt nope</code> prints a name and an error. Which version shows the name and hides the error?",
         opts=["<code>ls a.txt nope 2&gt;/dev/null</code>", "<code>ls a.txt nope &gt;/dev/null</code>",
               "<code>ls a.txt nope | grep -v nope</code>", "<code>ls a.txt nope &amp;&gt;/dev/null</code>"], a=0,
         proof=dict(kind="prints", code="touch a.txt\n(ls a.txt nope 2>/dev/null) 2>&1 | wc -l", text="1")),
    dict(id="r03.grep-one", t="mcq", q="<code>grep -q samba list.txt</code> exits with status 1. What does that mean?",
         opts=["The file was read, and no line contains <code>samba</code>",
               "The file does not exist", "One line matched", "<code>grep</code> was given a bad option"], a=0,
         proof=dict(kind="prints", code="echo nfs > list.txt\ngrep -q samba list.txt\necho \"status $?\"", text="status 1")),
    dict(id="r03.tail-f", t="mcq", q="You want to watch a log while a client connects, seeing each new line as it is written. Which command?",
         opts=["<code>tail -f /var/log/samba/log.smbd</code>", "<code>cat /var/log/samba/log.smbd</code>",
               "<code>head -f /var/log/samba/log.smbd</code>", "<code>tail -n 10 /var/log/samba/log.smbd</code>"], a=0),

    # ---- code ---------------------------------------------------------------
    dict(id="r03.count-errors", t="code",
         q="Print how many lines of <code>app.log</code> contain <code>error</code> in any case. Only the number.",
         a="grep -ci error app.log", test="{a}", fx="text", expect="3"),
    dict(id="r03.strip-comments", t="code",
         q="Print <code>share.conf</code> without its comment lines (some are indented) and without empty lines. One <code>grep</code>.",
         a="grep -v -e '^ *#' -e '^$' share.conf", test="{a}", fx="text",
         expect="[global]\n   workgroup = WORKGROUP\n   hosts allow = 192.0.2.\n[notes]\n   path = /srv/notes\n   read only = no"),
    dict(id="r03.save-errors", t="code",
         q="Run <code>ls a.txt nope</code> so that the name still prints on the screen and the error goes into <code>err.txt</code>.",
         a="ls a.txt nope 2> err.txt", test="touch a.txt\n{a}\ncat err.txt",
         expect="a.txt\nls: cannot access 'nope': No such file or directory"),
    dict(id="r03.append-line", t="code",
         q="Add the line <code>valid users = @share</code> to the end of <code>share.conf</code>, keeping everything already in it.",
         a="echo 'valid users = @share' >> share.conf", test="{a}\nwc -l < share.conf\ntail -n 1 share.conf", fx="text",
         expect="10\nvalid users = @share"),
])
