"""
ROUND r17 · Troubleshooting and the mental model
Lane A (W4), PLAN-linux-drill.md B4. Source: G § Troubleshooting and The mental
model; C § SAMBA TROUBLESHOOTING. Every item and sentence is new. The round
ties r05 (users and groups), r07 (the setgid bit, the umask), r13 and r14 (a
port, a firewall) and r15 (the share and its parser) into one skill: read a
symptom, name the layer at fault.

  · FIXTURES   people: user kim (no group but her own) and /srv/notes, 2770
               root:share.  team: people, plus /srv/team (750 root:root) holding
               /srv/team/notes (2770 root:share).  flat: people, plus /srv/flat
               (770 root:share, no setgid bit).  tree: people, plus /srv/tree
               with two folders and a file at mode 755 and 644.  All run as root
  · ROUND      13 cards: 6 out, 4 mcq (1 with a proof, 3 unproven), 3 code

**The spike, 2026-12-13: a symptom is real in the box when it is a Linux
symptom.** I ran each of these in the box twice, identical, before any card:

  · Acting as another user. The box has no `sudo`, `su` or `runuser`, but root
    can run `setpriv --reuid kim --regid kim --init-groups CMD`, which is what
    the guide's `sudo -u` probe does. `kim` (made by `useradd -M kim`) in the
    group-only directory: `touch: cannot touch '/srv/notes/probe': Permission
    denied`, status 1. As lin, a member of share: no error, `writable`.
  · A parent directory with no `x`. `namei -l /srv/team/notes` as ada prints
    `drwxr-x--- root root team`, then `notes - Permission denied` in place of
    the last row, and `ls` prints `ls: cannot access '/srv/team/notes':
    Permission denied`, status 2 — though the folder itself is `2770 root:share`
    and ada is a member. The share is open and unreachable.
  · A directory without the setgid bit: a file ada makes in `/srv/flat` is
    `-rw-r--r-- ada`; lin's `echo more >> /srv/flat/a` prints `bash: line 1:
    /srv/flat/a: Permission denied`.
  · A group added later. A process started as kim before `usermod -aG share
    kim` prints `kim` for `id -Gn`, and `id -Gn kim` afterwards prints `kim
    share`. A process started after the usermod sees both. The first needs two flag
    files: `/tmp/up` (the shell has finished `--init-groups`; `/tmp` needs `chmod 1777` first, it is 755 in the box).
    The background shell also needs `env -u BASH_ENV`: the box's step recorder
    is loaded by every bash through BASH_ENV, and two shells at once race on its
    pin FIFO, which hung the card in 2 of 3 round checks before `usermod`
    runs, and `/tmp/go` after it. With only `/tmp/go` the order is a race; the
    first spike run passed by luck and the round check caught it (lesson idea 3).
  · A port and a firewall, in the fixed network (as_root, net). With a
    listener (`nc -k -l -p 445`) and an input chain with `policy drop` and
    `ct state established,related accept`, `timeout 2 nc -zv 192.0.2.10 445`
    exits 124 and prints nothing; after `nft flush ruleset` it prints
    `Connection to 192.0.2.10 445 port [tcp/*] succeeded!` and exits 0; with
    the listener killed it prints `nc: connect to 192.0.2.10 port 445 (tcp)
    failed: Connection refused`, status 1. Without `-k`, nc quits after one
    connection and `kill` finds no process. Without the `ct state` rule the
    reply packet is dropped as well (r16's finding), so an `accept` for 445
    alone leaves 124.
  · The parser. `security = users` prints `WARNING: Ignoring invalid value
    'users' for parameter 'security'`; `server min protocol = SMB4`, `map to
    guest = Never Ever`, `server role = standalon` and `security = share` are
    refused the same way. `deadtime = soon`, `log level = loud`, `guest ok =
    maybe`, `max log size = big` and a free-text `workgroup = WORK GROUP # lab`
    print nothing, so a clean run is not proof (r15's finding, held).
  · A repair. `find /srv/tree -type d -exec chmod 2770 {} +` then `-type f
    ... chmod 660` leaves every folder `drwxrws---` and the file `-rw-rw----`.

**What stays unproven, and why:** smbd, smbpasswd and pdbedit do not run in the
box (no `/var/lib/samba`), so a read-only share, a missing passdb entry and a
hidden share are mcq with the reason on the card. Nothing here prints an
`NT_STATUS_` text a server wrote. `namei` shows the host's `/` and `srv`
rows; both are the box's own directories.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

PEOPLE = (
    "useradd -M kim\n"
    "mkdir -p /srv/notes\n"
    "chown root:share /srv/notes\n"
    "chmod 2770 /srv/notes\n"
)

FIXTURES: dict[str, str] = {
    "people": PEOPLE,
    "team": PEOPLE + "mkdir -p /srv/team/notes\nchown root:root /srv/team\nchmod 750 /srv/team\n"
                     "chown root:share /srv/team/notes\nchmod 2770 /srv/team/notes\n",
    "flat": PEOPLE + "mkdir /srv/flat\nchown root:share /srv/flat\nchmod 770 /srv/flat\n",
    "tree": PEOPLE + "mkdir -p /srv/tree/a/b\ntouch /srv/tree/a/f\nchown -R root:share /srv/tree\n"
                     "chmod -R 755 /srv/tree\nchmod 644 /srv/tree/a/f\n",
}


def AS(user: str, cmd: str) -> str:
    """The box's stand-in for `sudo -u USER CMD`: root drops to that user."""
    return f"setpriv --reuid {user} --regid {user} --init-groups {cmd}"


ROOT = ("In the box, as root. <code>setpriv --reuid kim --regid kim --init-groups</code> runs the command that "
        "follows as the user kim (the box has no <code>sudo -u</code>). ")
SHARE = "<code>/srv/notes</code> is <code>2770 root:share</code>; ada and lin are in <code>share</code>, kim is not. "

ROUND = dict(id="r17", title="Troubleshooting and the mental model",
             src="Guide: Troubleshooting, The mental model; cheatsheet: SAMBA TROUBLESHOOTING",
             mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r17.not-member", t="out", as_root=True, fx="people",
         q=ROOT + SHARE + "Kim tries to save a file. What does this print? (<code>2&gt;&amp;1</code> puts the "
           "error in the output.)",
         code=AS("kim", "touch /srv/notes/probe") + " 2>&1\necho \"status $?\"",
         a="touch: cannot touch '/srv/notes/probe': Permission denied\nstatus 1"),
    dict(id="r17.parent-dir", t="out", fx="team",
         q="In the box, as ada, a member of <code>share</code>. The share folder <code>/srv/team/notes</code> is "
           "<code>2770 root:share</code>, but its parent <code>/srv/team</code> is <code>750 root:root</code>. "
           "What does this print? (<code>namei -l</code> lists the owner and mode of every folder on the way.)",
         code="namei -l /srv/team/notes 2>&1",
         a="f: /srv/team/notes\ndrwxr-xr-x root root /\ndrwxr-xr-x root root srv\n"
           "drwxr-x--- root root team\n                      notes - Permission denied"),
    dict(id="r17.flat-group", t="out", as_root=True, fx="flat",
         q=ROOT + "<code>/srv/flat</code> is <code>770 root:share</code> with no setgid bit. Ada makes a file "
           "there; then lin, also a member of <code>share</code>, adds a line to it. What does this print?",
         code=AS("ada", "touch /srv/flat/a") + "\nstat -c '%A %G' /srv/flat/a\n"
              + AS("lin", "bash -c 'echo more >> /srv/flat/a'") + " 2>&1",
         a="-rw-r--r-- ada\nbash: line 1: /srv/flat/a: Permission denied"),
    dict(id="r17.stale-groups", t="out", as_root=True, fx="people",
         q=ROOT + "A shell for kim starts, signals that it is up and waits for the file <code>/tmp/go</code>. Then root adds kim "
           "to <code>share</code> and creates the file. The waiting shell then prints its groups; "
           "<code>id -Gn kim</code> prints them for the account. What does this print?",
         code="chmod 1777 /tmp\n" + AS("kim", "env -u BASH_ENV bash -c 'touch /tmp/up; while [ ! -e /tmp/go ]; do sleep 0.05; done; id -Gn'") + " > /tmp/old.txt &\n"
              "while [ ! -e /tmp/up ]; do sleep 0.05; done\n"
              "usermod -aG share kim\ntouch /tmp/go\nwait\ncat /tmp/old.txt\nid -Gn kim",
         a="kim\nkim share"),
    dict(id="r17.timeout-refused", t="out", as_root=True, net=True,
         q="In the box, as root, on its fixed address <code>192.0.2.10</code>. A stand-in server listens on 445. "
           "The input chain drops everything except replies to connections the box opened. Then the chain is "
           "flushed, then the server is stopped. After each step, <code>nc -zv</code> tests port 445. "
           "(<code>timeout 2</code> gives up after 2 seconds with status 124.) What does this print?",
         code="nc -k -l -p 445 > /dev/null &\np=$!\nsleep 0.3\n"
              "nft add table inet f\n"
              "nft 'add chain inet f input { type filter hook input priority 0; policy drop; }'\n"
              "nft add rule inet f input ct state established,related accept\n"
              "timeout 2 nc -zv 192.0.2.10 445; echo \"server up, firewall drops: $?\"\n"
              "nft flush ruleset\n"
              "nc -zv 192.0.2.10 445; echo \"server up, firewall open: $?\"\n"
              "kill $p\nwait $p 2>/dev/null\n"
              "nc -zv 192.0.2.10 445; echo \"server down, firewall open: $?\"",
         a="server up, firewall drops: 124\n"
           "Connection to 192.0.2.10 445 port [tcp/*] succeeded!\nserver up, firewall open: 0\n"
           "nc: connect to 192.0.2.10 port 445 (tcp) failed: Connection refused\nserver down, firewall open: 1"),
    dict(id="r17.parser-typo", t="out",
         q="In the box, in a folder you own: a <code>smb.conf</code> has <code>security = users</code>, "
           "with a stray <code>s</code>. <code>smbclient -s</code> reads it, and <code>grep WARNING</code> keeps "
           "the warning. What does this print?",
         code="cat > smb.conf <<'EOF'\n[global]\n   workgroup = WORKGROUP\n   security = users\nEOF\n"
              "smbclient -s smb.conf -d 1 -L 127.0.0.1 -N 2>&1 | grep WARNING",
         a="WARNING: Ignoring invalid value 'users' for parameter 'security'"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r17.read-only-save", t="mcq",
         unproven="smbd does not run in the box, so no client can open the share or try to save",
         q="Everyone in <code>share</code> logs in and sees the files. Nobody can save or delete: Windows says "
           "\"access denied\". The directory is <code>2770 root:share</code> and each user is a member. "
           "Which layer is at fault?",
         opts=["The share block: it has no <code>read only = no</code>, and a share is read-only by default",
               "Identity: the users are not in the group",
               "The filesystem: the mode 2770 forbids writing",
               "The firewall: port 445 is closed"], a=0),
    dict(id="r17.logon-failure", t="mcq",
         unproven="smbd, smbpasswd and pdbedit do not run in the box: there is no Samba password database",
         q="Lin exists in Linux and is in <code>share</code>. Every connection fails with "
           "<code>NT_STATUS_LOGON_FAILURE</code>, with the right password. <code>pdbedit -L</code> lists "
           "ada and nobody else. Which layer is at fault?",
         opts=["Authentication: lin was never added to Samba's own password list",
               "The filesystem: lin cannot enter the share's folder",
               "The network: the packets never arrive",
               "The share block: <code>valid users</code> names the wrong group"], a=0),
    dict(id="r17.take-samba-out", t="mcq", as_root=True, fx="people",
         q="A user gets \"permission denied\" on a share. Which single test tells you whether the fault is in "
           "Linux or in <code>smb.conf</code>?",
         opts=["Do the same action as that Linux user at the shell, with no Samba involved; if it fails there, the fix is "
               "in owners and modes, not in <code>smb.conf</code>",
               "Restart <code>smb</code> and try again",
               "Run <code>testparm</code>: it reports every permission fault on disk",
               "Ping the server: a reply proves the files are readable"], a=0,
         proof=dict(kind="prints", as_root=True, fx="people",
                    code=AS("kim", "touch /srv/notes/probe") + " 2>&1",
                    text="Permission denied")),
    dict(id="r17.hidden-share", t="mcq",
         unproven="smbd does not run in the box, so there is no share list to browse",
         q="<code>smbclient -L //SERVER_IP</code> lists the share <code>notes</code>, and typing its path works. "
           "Windows' network view does not show it. Which layer is at fault?",
         opts=["Discovery: the share is hidden from browsing, or the discovery daemon for that client "
               "(<code>wsdd</code> for Windows) is not running or not allowed through the firewall",
               "Authentication: the passdb has no entry",
               "The filesystem: the folder has no setgid bit",
               "Identity: the user is missing from the group"], a=0),

    # ---- code ---------------------------------------------------------------
    dict(id="r17.probe-as", t="code", as_root=True, fx="people",
         q="Test, with Samba out of the picture, whether the Linux user <code>lin</code> can write to "
           "<code>/srv/notes</code>: make the file <code>/srv/notes/probe</code> as lin with "
           "<code>setpriv --reuid lin --regid lin --init-groups</code>, and print <code>writable</code> only "
           "if that worked. One line.",
         a="setpriv --reuid lin --regid lin --init-groups touch /srv/notes/probe && echo writable",
         test="{a}", expect="writable"),
    dict(id="r17.repair-tree", t="code", as_root=True, fx="tree",
         q="<code>/srv/tree</code> holds folders at <code>755</code> and a file at <code>644</code>. Repair it "
           "in two <code>find</code> commands: every folder to <code>2770</code>, then every file to "
           "<code>660</code>. Use <code>-exec ... {} +</code>.",
         a="find /srv/tree -type d -exec chmod 2770 {} +\nfind /srv/tree -type f -exec chmod 660 {} +",
         test="{a}\nstat -c '%A %n' /srv/tree/a /srv/tree/a/b /srv/tree/a/f",
         expect="drwxrws--- /srv/tree/a\ndrwxrws--- /srv/tree/a/b\n-rw-rw---- /srv/tree/a/f"),
    dict(id="r17.port-test", t="code", net=True,
         q="Test from the box whether anything answers on <code>192.0.2.10</code> port 445, with "
           "<code>nc</code> in verbose, zero-I/O mode, and give up after 2 seconds with <code>-w 2</code>. "
           "Nothing listens, so it must report a refusal.",
         a="nc -zv -w 2 192.0.2.10 445",
         test="{a}",
         expect="nc: connect to 192.0.2.10 port 445 (tcp) failed: Connection refused"),
])
