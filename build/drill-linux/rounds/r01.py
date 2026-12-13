"""
ROUND r01 · The shell, the prompt and the file tree
Lane A (W4), PLAN-linux-drill.md B4. Every out answer, code test and mcq
proof below is run in the box twice by build/drill_linux.py; a pass means the
card shows exactly what the box printed.

  · FIXTURES   home: the home directory the ls and cd cards look at
  · ROUND      16 cards: 7 out, 6 mcq (4 with a proof), 3 code

Out answers are typed and compared exactly, and ls separates columns with a
tab wherever a gap reaches a multiple of 8. The hidden file is .bash_history
because, with notes and todo.txt, it keeps ls, ls -a and ls -A tab-free;
.profile and .bashrc each put a tab in one of the three.
"""

FIXTURES = {
    "home": "mkdir notes && touch todo.txt .bash_history notes/week1.txt"
            " && chown -R ada:ada notes todo.txt .bash_history",
}

# Arch's default prompt from /etc/skel/.bashrc, expanded by bash itself: the
# box has no interactive shell to draw a live one.
PROMPT = "PS1='[\\u@\\h \\W]\\$ '\ncd\necho \"${PS1@P}\""

ROUND = dict(id="r01", title="The shell, the prompt and the file tree", src="Guide: What Arch is; beyond the sources",
             mins="25 + 10", items=[
    dict(id="r01.pwd-start", t="out", q="You open a new terminal and type this. What does it print?",
         code="pwd", a="/home/ada"),
    dict(id="r01.tilde", t="out", q="What does this print?", code="echo ~/notes", a="/home/ada/notes"),
    dict(id="r01.cd-dash", t="out", q="You start in your home directory. What does the last line print?",
         code="cd /tmp\ncd /home\ncd -", a="/tmp"),
    dict(id="r01.dotdot", t="out", q="You start in <code>/home/ada</code>. What does this print?",
         code="cd notes\ncd ..\npwd", fx="home", a="/home/ada"),
    dict(id="r01.root-parent", t="out", q="What does this print?", code="cd /\ncd ..\npwd", a="/"),
    dict(id="r01.ls-plain", t="out",
         q="Your home holds a directory <code>notes</code> and the files <code>todo.txt</code> and "
           "<code>.bash_history</code>. What does this print?",
         code="ls", fx="home", a="notes  todo.txt"),
    dict(id="r01.ls-all", t="out",
         q="The same home: a directory <code>notes</code> and the files <code>todo.txt</code> and "
           "<code>.bash_history</code>. What does this print?",
         code="ls -a", fx="home", a=".  ..  .bash_history  notes  todo.txt"),

    dict(id="r01.whoami", t="mcq", q="Which command prints the name of the user you are logged in as?",
         opts=["<code>whoami</code>", "<code>pwd</code>", "<code>hostname</code>", "<code>ls ~</code>"], a=0,
         proof=dict(kind="prints", code="whoami", text="ada")),
    dict(id="r01.prompt-root", t="mcq", q="Your bash prompt ends in <code>#</code> instead of <code>$</code>. What does that tell you?",
         opts=["You are root, and any command can change the whole system",
               "The rest of the line is a comment, so the shell ignores it",
               "The shell is waiting for the rest of an unfinished command",
               "You are in the root directory, <code>/</code>"], a=0,
         proof=dict(kind="prints", code=PROMPT, as_root=True, text="[root@drillbox ~]#")),
    dict(id="r01.absolute", t="mcq", q="Which path names the same place whatever your current directory is?",
         opts=["<code>/home/ada/notes</code>", "<code>notes</code>", "<code>./notes</code>", "<code>../ada/notes</code>"], a=0,
         proof=dict(kind="prints", code="cd /tmp\nls -d /home/ada/notes", fx="home", text="/home/ada/notes")),
    dict(id="r01.builtin", t="mcq", q="Which of these is part of bash itself, not a separate program?",
         opts=["<code>cd</code>", "<code>ls</code>", "<code>whoami</code>", "<code>hostname</code>"], a=0,
         proof=dict(kind="prints", code="type cd", text="cd is a shell builtin")),
    dict(id="r01.etc", t="mcq", q="Where does a Linux system keep its system-wide settings files, such as Samba's?",
         opts=["<code>/etc</code>", "<code>/usr</code>", "<code>/var</code>", "<code>/home</code>"], a=0),
    dict(id="r01.option", t="mcq", q="In <code>ls -A notes</code>, what is <code>-A</code>?",
         opts=["An option: it changes how <code>ls</code> lists", "The directory <code>ls</code> lists",
               "The command", "A hidden file"], a=0),

    dict(id="r01.go-home", t="code",
         q="You are somewhere deep in the tree. Go to your home directory, then print where you are. Two commands.",
         a="cd\npwd", test="cd /tmp\n{a}", expect="/home/ada"),
    dict(id="r01.abs-cd", t="code",
         q="You are in <code>/tmp</code>. With one <code>cd</code> and an absolute path, go to the "
           "<code>notes</code> directory in <code>ada</code>'s home.",
         a="cd /home/ada/notes", test="cd /tmp\n{a}\npwd", fx="home", expect="/home/ada/notes"),
    dict(id="r01.list-hidden", t="code",
         q="List every name in the current directory, hidden ones included, but leave out <code>.</code> and <code>..</code>.",
         a="ls -A", test="{a}", fx="home", expect=".bash_history  notes  todo.txt"),
])
