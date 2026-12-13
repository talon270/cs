"""
ROUND r08 · sudo and root
Lane B (W5), PLAN-linux-drill.md B4. Source: G § sudo, and becoming an
administrator; C § USERS, GROUPS & SUDO (the sudo rows). Making users and
joining groups is round 5; this round starts from ada already in wheel.

  · FIXTURES   sudoers: a three-line /etc/sudoers (root, %wheel, @includedir),
               /etc/sudoers.d at 750, a group wheel (998) with ada in it, and a
               four-line /etc/pam.d/sudo that lets root through with no password
  · ROUND      13 cards: 6 out, 4 mcq (3 with a proof, 1 unproven), 3 code

**ada cannot run sudo in the box.** bwrap sets the no-new-privileges flag,
so a setuid sudo stops before it reads a rule; the lesson shows that refusal.
The box proves the policy from root's side instead: `sudo -l -U name` lists
what a user may do, and `sudo -u lin` runs a command as lin. Both need PAM to
let root in, which is all the fixture's pam.d file does. Your machine's
/etc/pam.d/sudo asks for your password; the lesson says so where it shows
the first `sudo -l -U`.

**The first sudo -u in a box prints one NUL byte** on the terminal, from
sudo's own pty. A terminal shows nothing for it; the checker compares bytes.
So no out answer starts with `sudo -u`; a lesson idea's first `sudo -u` is a
cell run for its effect, and the code card's test sends its output away.
Neither is an engine change.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

FIXTURES = {
    "sudoers": (
        "mkdir -p /etc/pam.d /etc/sudoers.d && chmod 750 /etc/sudoers.d\n"
        "printf '%s\\n' 'auth sufficient pam_rootok.so' 'auth required pam_deny.so'"
        " 'account required pam_permit.so' 'session required pam_permit.so' > /etc/pam.d/sudo\n"
        "printf '%s\\n' 'root ALL=(ALL:ALL) ALL' '%wheel ALL=(ALL:ALL) ALL' '@includedir /etc/sudoers.d'"
        " > /etc/sudoers\n"
        "chmod 440 /etc/sudoers\n"
        "groupadd -g 998 wheel && usermod -aG wheel ada\n"
    ),
}

SUDOERS = ("The box's <code>/etc/sudoers</code> holds three lines: <code>root ALL=(ALL:ALL) ALL</code>, "
           "<code>%wheel ALL=(ALL:ALL) ALL</code> and <code>@includedir /etc/sudoers.d</code>. "
           "ada is in <code>wheel</code>; lin is in <code>share</code> and not in <code>wheel</code>. ")

ROUND = dict(id="r08", title="sudo and root",
             src="Guide: sudo, and becoming an administrator; cheatsheet: USERS, GROUPS & SUDO", mins="25 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r08.root-id", t="out", as_root=True,
         q="In a box where you are root, what does this print?",
         code="id\nwhoami",
         a="uid=0(root) gid=0(root) groups=0(root)\nroot"),
    dict(id="r08.visudo-caret", t="out",
         q="In an empty <code>/home/ada</code>, as ada, what does this print?",
         code="echo '%wheel ALL=(ALL:ALL)' > draft\nvisudo -c -f draft",
         a="draft:1:21: syntax error\n%wheel ALL=(ALL:ALL)\n                    ^"),
    dict(id="r08.not-in-wheel", t="out", as_root=True, fx="sudoers",
         q=SUDOERS + "As root, what does this print?",
         code="sudo -l -U lin",
         a="User lin is not allowed to run sudo on drillbox."),
    dict(id="r08.bad-mode", t="out", as_root=True, fx="sudoers",
         q=SUDOERS + "As root, what does this print?",
         code="echo 'lin ALL=(ALL:ALL) ALL' > /etc/sudoers.d/10-lin\nvisudo -c",
         a="/etc/sudoers: parsed OK\n/etc/sudoers.d/10-lin: bad permissions, should be mode 0440"),
    dict(id="r08.dropin-dot", t="out", as_root=True, fx="sudoers",
         q=SUDOERS + "As root, what does this print?",
         code="echo 'lin ALL=(ALL:ALL) ALL' > /etc/sudoers.d/lin.conf\nchmod 440 /etc/sudoers.d/lin.conf\n"
              "sudo -l -U lin",
         a="User lin is not allowed to run sudo on drillbox."),
    dict(id="r08.sudo-cd", t="out", as_root=True, fx="sudoers",
         q=SUDOERS + "As root, what does this print?",
         code="sudo cd /root",
         a='sudo: cd: command not found\nsudo: "cd" is a shell built-in command, it cannot be run directly.\n'
           "sudo: the -s option may be used to run a privileged shell.\n"
           "sudo: the -D option may be used to run a command in a specific directory."),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r08.whose-password", t="mcq",
         q="ada is in <code>wheel</code> on a fresh Arch machine and types <code>sudo whoami</code>. "
           "Whose password does sudo ask for?",
         opts=["ada's own", "root's", "None: being in <code>wheel</code> is enough",
               "The password of any user in <code>wheel</code>"], a=0,
         unproven="sudo cannot run for ada in the box: bwrap sets the no-new-privileges flag, and the box's PAM "
                  "file asks nobody for a password"),
    dict(id="r08.percent", t="mcq",
         q="In a sudoers rule, what does the <code>%</code> in <code>%share ALL=(ALL:ALL) ALL</code> mean?",
         opts=["<code>share</code> is a group: the rule is for every member of it",
               "<code>share</code> is a user name", "The rule is commented out",
               "The rule applies to every user except <code>share</code>"], a=0,
         proof=dict(kind="prints", as_root=True, fx="sudoers",
                    code="echo '%share ALL=(ALL:ALL) ALL' > /etc/sudoers.d/20-share\n"
                         "chmod 440 /etc/sudoers.d/20-share\nsudo -l -U lin",
                    text="User lin may run the following commands on drillbox:\n    (ALL : ALL) ALL")),
    dict(id="r08.why-visudo", t="mcq",
         q="Why edit sudoers with <code>visudo</code> and not with <code>nano /etc/sudoers</code>?",
         opts=["visudo checks the syntax before it saves, so a typo cannot lock you out of sudo",
               "nano cannot open a file with mode 0440",
               "visudo asks for root's password, nano does not",
               "sudo reads only files that visudo wrote"], a=0,
         proof=dict(kind="refuses", code="echo '%wheel ALL=(ALL:ALL)' > draft\nvisudo -c -f draft",
                    text="syntax error")),
    dict(id="r08.redirect", t="mcq",
         q="On your machine, ada types <code>sudo echo hi &gt; /etc/motd</code> and gets "
           "<code>Permission denied</code>. Why?",
         opts=["ada's own shell opens <code>/etc/motd</code> for the <code>&gt;</code> before sudo starts",
               "<code>echo</code> is a shell built-in, so sudo cannot run it",
               "sudo never lets a command write in <code>/etc</code>",
               "The <code>&gt;</code> needs a second sudo password"], a=0,
         proof=dict(kind="prints", as_root=True, fx="sudoers",
                    code="sudo -u lin echo hi > note\nstat -c '%U %n' note",
                    text="root note")),

    # ---- code ---------------------------------------------------------------
    dict(id="r08.join-wheel", t="code", as_root=True, fx="sudoers",
         q=SUDOERS + "You are root. Give lin the rights the <code>%wheel</code> rule grants, and keep lin's "
           "other groups.",
         a="usermod -aG wheel lin", test="{a}\nsudo -l -U lin\nid -nG lin",
         expect="User lin may run the following commands on drillbox:\n    (ALL : ALL) ALL\nlin share wheel"),
    dict(id="r08.check-draft", t="code",
         q="You wrote a rule into the file <code>draft</code>. Check its syntax as a sudoers file, "
           "without installing it.",
         a="visudo -c -f draft", test="echo 'lin ALL=(ALL:ALL) ALL' > draft\n{a}", expect="draft: parsed OK"),
    dict(id="r08.tee", t="code", as_root=True, fx="sudoers",
         q="You are root. Write the line <code>hi</code> into <code>/home/lin/note</code> so that lin, not "
           "root, owns the new file: one pipe, with the write done by <code>sudo -u lin</code>.",
         a="echo hi | sudo -u lin tee /home/lin/note",
         test="{a} > /dev/null 2>&1\nstat -c '%U %n' /home/lin/note\ncat /home/lin/note",
         expect="lin /home/lin/note\nhi"),
])
