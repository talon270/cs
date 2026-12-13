"""
ROUND r05 · Users and groups: id, /etc/passwd, /etc/group
Lane A (W4), PLAN-linux-drill.md B4. Source: G § Users, passwords, and group
membership; C § USERS, GROUPS & SUDO. sudo itself is round 8.

  · FIXTURES   lin2: a user lin2 (1002) with a home, already in a new group
               audit (1101), for the card that adds a second group
  · ROUND      15 cards: 8 out, 4 mcq (3 with a proof), 3 code

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box
printed. Cards that change accounts run as root (as_root), because the box's
ada is refused, as on any machine. No card prints /etc/shadow for a new
user: useradd writes today's day number there, and the clock guard refuses it.

The A8 guard in drill_linux.code_faults exempts the argument after -s or
--shell of useradd and usermod (W3, 2026-12-12), so r05.samba-account and the
lesson's `useradd -M -s /usr/bin/nologin` cell run in the box like the rest.
"""
from __future__ import annotations

FIXTURES = {
    "lin2": "useradd -m lin2 && groupadd audit && usermod -aG audit lin2",
}

ROUND = dict(id="r05", title="Users and groups: id, /etc/passwd, /etc/group",
             src="Guide: Users, passwords, and group membership; cheatsheet: USERS, GROUPS & SUDO", mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r05.new-user-id", t="out", as_root=True,
         q="The box holds root (0), ada (1000), lin (1001) and nobody. As root, what does this print?",
         code="useradd -m lin2\nid lin2", a="uid=1002(lin2) gid=1002(lin2) groups=1002(lin2)"),
    dict(id="r05.cut-fields", t="out",
         q="lin's line in <code>/etc/passwd</code> is <code>lin:x:1001:1001:Lin:/home/lin:/usr/bin/bash</code>. What does this print?",
         code="getent passwd lin | cut -d: -f3,6", a="1001:/home/lin"),
    dict(id="r05.primary-hidden", t="out",
         q="<code>id</code> as ada prints <code>uid=1000(ada) gid=1000(ada) groups=1000(ada),1100(share)</code>. What does this print?",
         code="getent group ada", a="ada:x:1000:"),
    dict(id="r05.bare-g", t="out", as_root=True,
         q="As root, what does the last line print?",
         code="useradd -m lin2\ngroupadd audit\nusermod -aG share lin2\nusermod -G audit lin2\nid lin2",
         a="uid=1002(lin2) gid=1002(lin2) groups=1002(lin2),1101(audit)"),
    dict(id="r05.new-login", t="out", as_root=True,
         q="root is in no group but <code>root</code>. In one root shell, what does this print?",
         code="usermod -aG share root\nid -nG\nid -nG root", a="root\nroot share"),
    dict(id="r05.shadow-denied", t="out", q="As ada, what does this print?",
         code="cat /etc/shadow", a="cat: /etc/shadow: Permission denied"),
    dict(id="r05.gpasswd-d", t="out", as_root=True,
         q="<code>share</code>'s line is <code>share:x:1100:ada,lin</code>. As root, what does this print?",
         code="gpasswd -d lin share\ngetent group share",
         a="Removing user lin from group share\nshare:x:1100:ada"),
    dict(id="r05.orphan", t="out", as_root=True,
         q="As root, what does the last line print?",
         code="useradd -m lin3\ntouch /srv/plan.txt\nchown lin3:lin3 /srv/plan.txt\nuserdel -r lin3\nls -l /srv/plan.txt",
         a="-rw-r--r-- 1 1002 1002 0 Jan  1  2026 /srv/plan.txt"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r05.why-a", t="mcq",
         q="lin2 is in <code>audit</code>. Why does <code>usermod -aG share lin2</code> need the <code>-a</code>?",
         opts=["Without it, <code>-G</code> replaces lin2's supplementary groups, so <code>audit</code> would be dropped",
               "Without it, <code>usermod</code> refuses to change a user who is already in a group",
               "<code>-a</code> makes the change take effect without a new login",
               "<code>-a</code> adds lin2 as the group's administrator"], a=0,
         proof=dict(kind="prints", as_root=True, fx="lin2", code="usermod -G share lin2\nid -nG lin2", text="lin2 share\n")),
    dict(id="r05.samba-account", t="mcq",
         q="An account should use the Samba share but never log in at a terminal, and needs no home directory. Which command makes it?",
         opts=["<code>useradd -M -s /usr/bin/nologin smb1</code>", "<code>useradd -m smb1</code>",
               "<code>useradd -r smb1</code>", "<code>useradd -m -G share smb1</code>"], a=0,
         proof=dict(kind="prints", as_root=True, code="useradd -M -s /usr/bin/nologin smb1\ngetent passwd smb1\nls -d /home/smb1",
                    text="/home/smb1:/usr/bin/nologin\nls: cannot access '/home/smb1': No such file or directory")),
    dict(id="r05.passwd-x", t="mcq",
         q="Field 2 of every line in <code>/etc/passwd</code> is <code>x</code>. What does it mean?",
         opts=["The password hash is kept in <code>/etc/shadow</code>, which only root can read",
               "The account has no password", "The account is locked",
               "The account may run programs (execute)"], a=0,
         proof=dict(kind="prints", as_root=True, code="getent shadow ada", text="ada:!*:")),
    dict(id="r05.arch-tool", t="mcq", q="Which command makes a new account on a fresh Arch install?",
         opts=["<code>useradd</code>", "<code>adduser</code>", "<code>newuser</code>", "<code>usermod -n</code>"], a=0),

    # ---- code ---------------------------------------------------------------
    dict(id="r05.make-member", t="code", as_root=True,
         q="As root: make the user <code>lin2</code> with a home directory, as a member of <code>share</code>.",
         a="useradd -m -G share lin2", test="{a}\nid lin2\nls -d /home/lin2",
         expect="uid=1002(lin2) gid=1002(lin2) groups=1002(lin2),1100(share)\n/home/lin2"),
    dict(id="r05.shell-of", t="code",
         q="Print only lin's login shell, read from the account database. Nothing else on the line.",
         a="getent passwd lin | cut -d: -f7", test="{a}", expect="/usr/bin/bash"),
    dict(id="r05.add-keep", t="code", as_root=True, fx="lin2",
         q="As root: lin2 is in <code>audit</code>. Add lin2 to <code>share</code> as well, keeping <code>audit</code>.",
         a="usermod -aG share lin2", test="{a}\nid -nG lin2", expect="lin2 share audit"),
])
