"""
ROUND r15 · Samba I: build a share
Lane A (W4), PLAN-linux-drill.md B4. Source: G § Samba, Steps 1-5;
C § SAMBA SETUP and smb.conf REFERENCE; the audit's A1 (an inline comment after
a value). Every item and every sentence is new; the sources give the commands,
the box gives the output.

  · FIXTURES   share: /srv/notes, root:share, 2770.  both: the same, plus
               /srv/flat, root:share, 770 with no setgid bit. Both run as root
  · ROUND      16 cards: 8 out, 4 mcq (1 with a proof, 3 unproven), 4 code

**What the box can show of a Samba share is its file side only.** Spiked
2026-12-13, each run twice, identical:

  · Works: a directory for the share (mkdir, chown root:share, chmod 2770);
    `stat -c '%A %U %G'` reads it as `drwxrws--- root share`. As ada, who is in
    `share`, a file made in `/srv/flat` (770) gets group `ada`, one made in the
    2770 `/srv/notes` gets group `share`; a subdirectory inherits both the group
    and the `s`. Under umask 022 a new file is `-rw-r--r--`, so the group
    cannot write; under 007 it is `-rw-rw----`. `chmod 770` and `chmod 0755` on
    a 2770 directory keep the setgid bit (r07's finding); `stat` after
    `chmod 770` still reads `drwxrws---`. `useradd -M -s /usr/bin/nologin smb1`
    writes `smb1:x:1002:1002::/home/smb1:/usr/bin/nologin`.
  · Works, as a parser: `smbclient -s smb.conf -d 1 -L 127.0.0.1 -N` (smbclient
    4.25.1) prints `WARNING: Ignoring invalid value 'SMB2 # refuse SMB1' for
    parameter 'client min protocol'` for the audit's A1 trap, and
    `Unknown parameter encountered: "server min protocl"` for a misspelt name.
    Both are in `[global]`. The call then fails to connect, which is no
    answer. Only `[global]` is read: a misspelt parameter inside `[share]`
    printed nothing, so a clean run proves little about the share block.
  · Not in the box: `testparm` (the tool that reads every section), `smbd`,
    `nmbd`, `smbpasswd`, `pdbedit` (no `/var/lib/samba`; `net` fails with "No
    builtin nor plugin backend for tdbsam found"). `runuser` aborts, and `su`
    needs setuid, so the box acts as another user only through ada.
  · Every claim about what smbd does with a mask, a `valid users` line or a
    password is `unproven`. The shell arithmetic in `r15.mask-math` shows the
    rule as numbers; it does not show smbd applying it.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

SHARE = (
    "mkdir -p /srv/notes\n"
    "chown root:share /srv/notes\n"
    "chmod 2770 /srv/notes\n"
)

FIXTURES: dict[str, str] = {
    "share": SHARE,
    "both": SHARE + "mkdir -p /srv/flat\nchown root:share /srv/flat\nchmod 770 /srv/flat\n",
}

BOX = "In the box, as ada (a member of <code>share</code>), with <code>/srv/notes</code> already made, "
CONF = ("cat > smb.conf <<'EOF'\n"
        "[global]\n"
        "   workgroup = WORKGROUP\n"
        "   %s\n"
        "EOF\n")
PARSE = "smbclient -s smb.conf -d 1 -L 127.0.0.1 -N 2>&1"

ROUND = dict(id="r15", title="Samba I: build a share",
             src="Guide: Samba, Steps 1-5; cheatsheet: SAMBA SETUP, smb.conf REFERENCE",
             mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r15.mkshare", t="out", as_root=True,
         q="In the box, as root: the share's directory is made, handed to the group <code>share</code> and "
           "given the mode <code>2770</code>. What does <code>stat</code> print for it? "
           "(<code>%A</code> is the mode in letters.)",
         code="mkdir /srv/notes\nchown root:share /srv/notes\nchmod 2770 /srv/notes\n"
              "stat -c '%A %U %G' /srv/notes",
         a="drwxrws--- root share"),
    dict(id="r15.inherit", t="out", fx="both",
         q="In the box, as ada, with two group directories made: <code>/srv/flat</code> (mode 770) and "
           "<code>/srv/notes</code> (mode 2770), both group <code>share</code>. Ada's own group is "
           "<code>ada</code>. Which group does each new file get?",
         code="touch /srv/flat/a /srv/notes/a\nstat -c '%n %G' /srv/flat/a /srv/notes/a",
         a="/srv/flat/a ada\n/srv/notes/a share"),
    dict(id="r15.file-mode", t="out", fx="share",
         q=BOX + "under the umask 022. What mode and group does a new file get?",
         code="umask 022\ntouch /srv/notes/f\nstat -c '%A %G' /srv/notes/f",
         a="-rw-r--r-- share"),
    dict(id="r15.subdir", t="out", fx="share",
         q=BOX + "under the umask 022. Ada makes a folder and a folder inside it. What does <code>stat</code> print?",
         code="umask 022\nmkdir /srv/notes/sub\nmkdir /srv/notes/sub/deep\n"
              "stat -c '%A %G' /srv/notes/sub /srv/notes/sub/deep",
         a="drwxr-sr-x share\ndrwxr-sr-x share"),
    dict(id="r15.keep-setgid", t="out", as_root=True, fx="share",
         q="In the box, as root, with <code>/srv/notes</code> made as <code>2770</code>. Someone runs "
           "<code>chmod 770</code> on it, with three digits. What is its mode afterwards?",
         code="chmod 770 /srv/notes\nstat -c %A /srv/notes",
         a="drwxrws---"),
    dict(id="r15.mask-math", t="out",
         q="The rule behind <code>create mask</code> and <code>force create mode</code>, as shell arithmetic "
           "only (smbd is not run): a mask <b>ands</b> the requested mode, a force mode <b>ors</b> bits in. "
           "A client asks for <code>0666</code>, then <code>0644</code>; the mask is <code>0660</code>. "
           "The third line ors <code>0020</code> into the second result. What does this print?",
         code="printf '%04o\\n' $((0666 & 0660)) $((0644 & 0660)) $(((0644 & 0660) | 0020))",
         a="0660\n0640\n0660"),
    dict(id="r15.comment-trap", t="out",
         q="In the box, in a folder you own: a <code>smb.conf</code> has a comment after a value. "
           "<code>smbclient -s</code> reads it, and <code>grep</code> keeps the warning. What does this print?",
         code=CONF % "client min protocol = SMB2 # refuse SMB1" + PARSE + " | grep WARNING",
         a="WARNING: Ignoring invalid value 'SMB2 # refuse SMB1' for parameter 'client min protocol'"),
    dict(id="r15.share-blind", t="out",
         q="In the box, in a folder you own: this <code>smb.conf</code> misspells <code>create mask</code> "
           "inside the <code>[share]</code> block. <code>grep -c</code> counts the lines from "
           "<code>smbclient -s</code> that hold <code>WARNING</code> or <code>Unknown</code>. "
           "What does this print?",
         code="cat > smb.conf <<'EOF'\n[global]\n   workgroup = WORKGROUP\n[share]\n   path = /srv/notes\n"
              "   craete mask = 0660\nEOF\n" + PARSE + " | grep -c -E 'WARNING|Unknown'",
         a="0"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r15.two-passwords", t="mcq",
         unproven="smbd and smbpasswd do not run in the box: there is no Samba password database",
         q="<code>lin</code> is a Linux user in the group <code>share</code>. Nobody ran "
           "<code>smbpasswd -a lin</code>. What happens when lin connects to the share?",
         opts=["The login fails: Samba keeps its own password list, and lin is not in it",
               "It works with lin's Linux password",
               "It works with no password, because lin is in the group",
               "Samba creates the entry on the first connection"], a=0),
    dict(id="r15.mask-ceiling", t="mcq",
         unproven="smbd does not run in the box; r15.mask-math shows the arithmetic only",
         q="The share has <code>create mask = 0660</code> and no force line. A Windows client saves a file "
           "that asks for mode <code>0644</code>. What mode does the file get on disk?",
         opts=["<code>0640</code>: a mask only removes bits, so the group still cannot write",
               "<code>0660</code>: the mask sets the mode",
               "<code>0644</code>: the mask only checks the mode",
               "<code>0666</code>: Samba ignores the request"], a=0),
    dict(id="r15.read-default", t="mcq",
         unproven="smbd does not run in the box, so no client can try to save a file",
         q="A share block holds <code>path</code>, <code>valid users = @share</code> and "
           "<code>guest ok = no</code>, and nothing about writing. Members of <code>share</code> connect. "
           "What can they do?",
         opts=["Read only: a share is read-only until the block says <code>read only = no</code>",
               "Read and write: the directory's mode 2770 decides",
               "Nothing: <code>valid users</code> needs a second line to allow reading",
               "Write only: reading needs <code>browseable = yes</code>"], a=0),
    dict(id="r15.parser-scope", t="mcq",
         q="<code>smbclient -s smb.conf</code> reads the file and warns about a bad line. Which mistake does "
           "it report?",
         opts=["One in the <code>[global]</code> block only; the same typo in <code>[share]</code> passes with no warning",
               "One in any block: it reads every section the way <code>testparm</code> does",
               "One in <code>[share]</code> only; it skips <code>[global]</code>",
               "None: it never reads the file you name"], a=0,
         proof=dict(kind="prints",
                    code="cat > smb.conf <<'EOF'\n[global]\n   workgroup = WORKGROUP\n[share]\n   path = /srv/notes\n"
                         "   craete mask = 0660\nEOF\n"
                         "echo \"reported: $(" + PARSE + " | grep -c -E 'WARNING|Unknown')\"",
                    text="reported: 0")),

    # ---- code ---------------------------------------------------------------
    dict(id="r15.set-setgid", t="code", as_root=True,
         q="<code>/srv/notes</code> exists and belongs to root. Give it to the group <code>share</code> and set "
           "the mode <code>2770</code>, in two commands.",
         a="chown root:share /srv/notes\nchmod 2770 /srv/notes",
         test="mkdir /srv/notes\n{a}\nstat -c '%A %U %G' /srv/notes", expect="drwxrws--- root share"),
    dict(id="r15.umask-group", t="code", fx="share",
         q="Ada's files in the share must come out with the mode <code>660</code>. Set the umask in one command, "
           "before the file is made.",
         a="umask 007",
         test="{a}\ntouch /srv/notes/f\nstat -c %a /srv/notes/f", expect="660"),
    dict(id="r15.service-account", t="code", as_root=True,
         q="Make a Linux account <code>smb1</code> for Samba to use: no home directory, and "
           "<code>/usr/bin/nologin</code> as its shell, in one command.",
         a="useradd -M -s /usr/bin/nologin smb1",
         test="{a}\ngetent passwd smb1 | cut -d: -f1,7", expect="smb1:/usr/bin/nologin"),
    dict(id="r15.check-conf", t="code",
         q="A <code>smb.conf</code> is in the current folder. Run the client's parser on it with "
           "<code>-d 1</code> and show only the lines with <code>WARNING</code> or <code>Unknown</code>.",
         a=PARSE + " | grep -E 'WARNING|Unknown'",
         test=CONF % "server min protocl = SMB2" + "{a}",
         expect="Unknown parameter encountered: \"server min protocl\""),
])
