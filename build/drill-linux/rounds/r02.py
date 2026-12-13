"""
ROUND r02 · Files: make, copy, move, remove, globs
Lane B (PLAN-linux-drill.md B4). Beyond the sources: the guide uses every
command here and teaches none of them.

  · out    9 cards: what a command prints, errors included (the box runs on a
           pty, so stderr is on the screen as it is on yours)
  · mcq    4 cards, each with a proof the box ran
  · code   4 cards, each model answer run against a test

Every card starts in an empty /home/ada unless it names a fixture. Each answer
is what the box printed, twice; a card that teaches a trap shows the trap's
real error text, not a paraphrase.
"""
from __future__ import annotations

FIXTURES = {
    "notes": "mkdir notes && touch notes/a.txt notes/b.txt && chown -R ada:ada notes",
    "logs": "mkdir logs && touch a.log b.log notes.txt && chown ada:ada logs a.log b.log notes.txt",
}

EMPTY = "In an empty directory, what does this print?"

ROUND = dict(id="r02", title="Files: make, copy, move, remove, globs", src="Beyond the sources", mins="25 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r02.mkdir-parent", t="out", q=EMPTY, code="mkdir proj/src",
         a="mkdir: cannot create directory 'proj/src': No such file or directory"),
    dict(id="r02.cp-no-r", t="out", q=EMPTY, code="mkdir notes\ncp notes bak\nls",
         a="cp: -r not specified; omitting directory 'notes'\nnotes"),
    dict(id="r02.cp-r-twice", t="out", q=EMPTY + " The same <code>cp</code> line runs twice.",
         code="mkdir notes\ntouch notes/a.txt\ncp -r notes bak\ncp -r notes bak\nls bak",
         a="a.txt  notes"),
    dict(id="r02.mv-three", t="out", q=EMPTY, code="touch a.txt b.txt\nmv a.txt b.txt c.txt",
         a="mv: target 'c.txt': No such file or directory"),
    dict(id="r02.rmdir-full", t="out", q=EMPTY, code="mkdir old\ntouch old/a.txt\nrmdir old",
         a="rmdir: failed to remove 'old': Directory not empty"),
    dict(id="r02.glob-one", t="out", q=EMPTY, code="touch a1 a2 a10 b1\necho a?",
         a="a1 a2"),
    dict(id="r02.glob-none", t="out", q=EMPTY + " (bash)", code="touch a.txt\nrm *.log",
         a="rm: cannot remove '*.log': No such file or directory"),
    dict(id="r02.glob-hidden", t="out", q=EMPTY, code="touch .env a.txt b.txt\necho *",
         a="a.txt b.txt"),
    dict(id="r02.space-split", t="out", q=EMPTY, code="touch my notes.txt\nls",
         a="my  notes.txt"),
    # ---- mcq ----------------------------------------------------------------
    dict(id="r02.rm-tree", t="mcq", q="Which command removes the directory <code>old</code> and everything in it?",
         opts=["<code>rm -r old</code>", "<code>rmdir old</code>", "<code>rm old</code>", "<code>rm -f old</code>"], a=0,
         proof=dict(kind="prints", code="mkdir -p old/sub\ntouch old/a.txt old/sub/b.txt\nrm -r old && echo gone",
                    text="gone")),
    dict(id="r02.who-expands", t="mcq", q="In <code>rm *.txt</code>, what turns <code>*.txt</code> into a list of file names?",
         opts=["The shell, before <code>rm</code> starts", "<code>rm</code>, as it reads its arguments",
               "The kernel, when <code>rm</code> opens each file", "Nothing: <code>rm</code> receives <code>*.txt</code> and matches it itself"],
         a=0, proof=dict(kind="prints", code="touch a.txt b.txt\necho *.txt", text="a.txt b.txt")),
    dict(id="r02.mv-dir", t="mcq", q="Rename the directory <code>drafts</code>, which holds files, to <code>final</code>.",
         opts=["<code>mv drafts final</code>", "<code>mv -r drafts final</code>", "<code>cp drafts final</code>",
               "<code>rmdir drafts final</code>"], a=0,
         proof=dict(kind="prints", code="mkdir drafts\ntouch drafts/a.txt\nmv drafts final\nls final", text="a.txt")),
    dict(id="r02.brace-glob", t="mcq", q="In an empty directory, which command prints <code>x.txt y.txt</code>?",
         opts=["<code>echo {x,y}.txt</code>", "<code>echo [xy].txt</code>", "<code>echo ?.txt</code>", "<code>echo *.txt</code>"],
         a=0, proof=dict(kind="prints", code="echo {x,y}.txt", text="x.txt y.txt")),
    # ---- code ---------------------------------------------------------------
    dict(id="r02.make-tree", t="code",
         q="In an empty directory, make <code>proj/src/lib</code> with one command.",
         a="mkdir -p proj/src/lib", test="{a}\nls -d proj/src/lib", expect="proj/src/lib"),
    dict(id="r02.copy-dir", t="code", fx="notes",
         q="The directory <code>notes</code> holds two files. Copy it, with its files, to a new directory <code>notes.bak</code>.",
         a="cp -r notes notes.bak", test="{a}\nls notes.bak", expect="a.txt  b.txt"),
    dict(id="r02.move-logs", t="code", fx="logs",
         q="The directory holds <code>a.log</code>, <code>b.log</code>, <code>notes.txt</code> and a directory <code>logs</code>. "
           "Move every file that ends in <code>.log</code> into <code>logs</code>, with one command.",
         a="mv *.log logs", test="{a}\nls logs\nls", expect="a.log  b.log\nlogs  notes.txt"),
    dict(id="r02.space-name", t="code",
         q="Make one empty file whose name is <code>my notes.txt</code>, space included.",
         a='touch "my notes.txt"', test="{a}\nls | cat", expect="my notes.txt"),
])
