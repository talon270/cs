"""
ROUND r04 · Shell scripts: variables, quoting, if, for, $?
Lane B (PLAN-linux-drill.md B4). Beyond the sources: the guide's scripts use
every idea here and teach none of them.

  · out    9 cards: what a line or a short script prints, errors included.
           A card whose error names a line writes a script with a
           here-document and runs it with `bash s.sh`, so the error reads
           `s.sh: line 1:` as it would on your machine, not the box's own
           card file
  · mcq    4 cards, each with a proof the box ran
  · code   3 cards, each model answer run against a test

Every card starts in an empty /home/ada as ada. Each answer is what the box
printed, twice.
"""
from __future__ import annotations

FIXTURES: dict[str, str] = {}

EMPTY = "In an empty directory, what does this print?"

ROUND = dict(id="r04", title="Shell scripts: variables, quoting, if, for, $?", src="Beyond the sources",
             mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r04.assign-space", t="out", q=EMPTY,
         code="cat > s.sh <<'EOF'\nname = lin\necho \"hi $name\"\nEOF\nbash s.sh",
         a="s.sh: line 1: name: command not found\nhi"),
    dict(id="r04.rm-unquoted", t="out", q=EMPTY,
         code='f="old notes.txt"\ntouch "$f"\nrm $f\nls',
         a="rm: cannot remove 'old': No such file or directory\n"
           "rm: cannot remove 'notes.txt': No such file or directory\n'old notes.txt'"),
    dict(id="r04.status-twice", t="out", q=EMPTY,
         code="ls nothing\necho $?\necho $?",
         a="ls: cannot access 'nothing': No such file or directory\n2\n0"),
    dict(id="r04.and-or", t="out", q=EMPTY + " The same line runs twice.",
         code="mkdir d && echo made || echo failed\nmkdir d && echo made || echo failed",
         a="made\nmkdir: cannot create directory 'd': File exists\nfailed"),
    dict(id="r04.bracket-space", t="out", q=EMPTY,
         code="cat > s.sh <<'EOF'\nx=1\nif [$x = 1]; then echo yes; else echo no; fi\nEOF\nbash s.sh",
         a="s.sh: line 2: [1: command not found\nno"),
    dict(id="r04.empty-unquoted", t="out", q=EMPTY,
         code="cat > s.sh <<'EOF'\nx=\nif [ $x = 1 ]; then echo one; else echo \"not one\"; fi\nEOF\nbash s.sh",
         a="s.sh: line 2: [: =: unary operator expected\nnot one"),
    dict(id="r04.gt-redirect", t="out", q=EMPTY,
         code="if [ 3 > 20 ]; then echo yes; else echo no; fi\nls",
         a="yes\n20"),
    dict(id="r04.for-glob-none", t="out", q=EMPTY + " (bash)",
         code='for f in *.log; do echo "found $f"; done',
         a="found *.log"),
    dict(id="r04.export-later", t="out", q=EMPTY,
         code="y=7\nexport y\ny=8\nbash -c 'echo \"[$y]\"'",
         a="[8]"),
    # ---- mcq ----------------------------------------------------------------
    dict(id="r04.noexec", t="mcq",
         q="You wrote <code>tidy.sh</code>, and <code>./tidy.sh</code> stops with <code>Permission denied</code>. "
           "Which command lets <code>./tidy.sh</code> run?",
         opts=["<code>chmod +x tidy.sh</code>", "<code>sudo ./tidy.sh</code>",
               "Add <code>#!/bin/bash</code> as the first line", "<code>export tidy.sh</code>"], a=0,
         proof=dict(kind="prints",
                    code="printf '#!/bin/bash\\necho tidied\\n' > tidy.sh\n./tidy.sh\nchmod +x tidy.sh\n./tidy.sh",
                    text="Permission denied\ntidied")),
    dict(id="r04.dot-slash", t="mcq",
         q="<code>hello.sh</code> is in the current directory and has its execute bit. Why does typing "
           "<code>hello.sh</code> print <code>command not found</code>, when <code>./hello.sh</code> runs?",
         opts=["The shell looks for a bare name only in the directories in <code>PATH</code>, and the current "
               "directory is not one of them",
               "A script needs <code>bash</code> in front of it every time",
               "The <code>.sh</code> ending hides the file from the shell",
               "The shebang line is read only when the name starts with <code>./</code>"], a=0,
         proof=dict(kind="prints",
                    code="printf '#!/bin/bash\\necho hi\\n' > hello.sh\nchmod +x hello.sh\nhello.sh\n"
                         "PATH=\"$PATH:$PWD\"\nhello.sh",
                    text="hello.sh: command not found\nhi")),
    dict(id="r04.cmd-subst", t="mcq", q="Which line stores the path of the current directory in <code>dir</code>?",
         opts=["<code>dir=$(pwd)</code>", "<code>dir=pwd</code>", "<code>dir='$(pwd)'</code>", "<code>dir = $(pwd)</code>"],
         a=0, proof=dict(kind="prints", code='dir=$(pwd)\necho "[$dir]"', text="[/home/ada]")),
    dict(id="r04.all-args", t="mcq",
         q="A script must run <code>rm</code> once on each of its arguments, and an argument may hold a space. "
           "Which loop does it?",
         opts=['<code>for a in "$@"; do rm "$a"; done</code>', '<code>for a in $@; do rm "$a"; done</code>',
               '<code>for a in "$#"; do rm "$a"; done</code>', '<code>for a in "$1"; do rm "$a"; done</code>'], a=0,
         proof=dict(kind="prints",
                    code="cat > clean.sh <<'EOF'\nfor a in \"$@\"; do rm \"$a\"; done\nEOF\n"
                         'touch "my notes.txt" b.txt\nbash clean.sh "my notes.txt" b.txt\nls\necho "left: $(ls | wc -l)"',
                    text="left: 1")),
    # ---- code ---------------------------------------------------------------
    dict(id="r04.loop-make", t="code",
         q="In an empty directory, make the empty files <code>day1.txt</code> to <code>day5.txt</code> with one "
           "<code>for</code> loop.",
         a='for n in 1 2 3 4 5; do touch "day$n.txt"; done', test="{a}\nls",
         expect="day1.txt  day2.txt  day3.txt  day4.txt\tday5.txt"),
    dict(id="r04.if-file", t="code",
         q="Write one <code>if</code> line that prints <code>found</code> when <code>config.txt</code> is a regular "
           "file in the current directory, and <code>missing</code> when it is not.",
         a='if [ -f config.txt ]; then echo found; else echo missing; fi',
         test="{a}\ntouch config.txt\n{a}\nrm config.txt\nmkdir config.txt\n{a}", expect="missing\nfound\nmissing"),
    dict(id="r04.greet", t="code",
         q="Write the script <code>greet.sh</code>: started as <code>bash greet.sh NAME</code>, it prints "
           "<code>hello, NAME</code>. A name with a space in it, passed in quotes, prints whole.",
         a='#!/bin/bash\necho "hello, $1"',
         test="cat > greet.sh <<'EOF'\n{a}\nEOF\nbash greet.sh ada\nbash greet.sh \"ada lovelace\"",
         expect="hello, ada\nhello, ada lovelace"),
])
