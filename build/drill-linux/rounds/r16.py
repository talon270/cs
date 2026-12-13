"""
ROUND r16 · Samba II: start, open, connect, harden
Lane B (W5), PLAN-linux-drill.md B4. Source: G § Step 6 (Start the services),
Step 7 (Open the firewall), Hardening & cross-platform access; C § SAMBA —
CLIENTS and DAY-TO-DAY.

  · FIXTURES   none. Every card writes its own smb.conf, creds or fstab in
               /home/ada, so nothing is owned by root
  · ROUND      16 cards: 7 out, 6 mcq (2 with a proof, 4 unproven), 3 code
               (2 proven, 1 unproven)

**The Rounds table said "parser only". The box runs six more things.** I ran
each twice in the box before writing a card:

  · smbclient 4.25.1 is a binary here, and `smbclient -s smb.conf -L 127.0.0.1
    -N` parses the file as smbd does, then tries to connect. Nothing listens in
    the box, so it always ends in `do_connect: Connection to 127.0.0.1 failed
    (Error NT_STATUS_CONNECTION_REFUSED)`, exit 1, on a box with or without
    the fixed network. Without `-s` it also prints `Can't load
    /etc/samba/smb.conf`, because the box has none: every card passes `-s`
  · The parser's verdicts: `server min protocol = SMB2   # refuse SMB1` prints
    `WARNING: Ignoring invalid value 'SMB2 # refuse SMB1' for parameter
    'server min protocol'` (an inline comment is part of the value), the value
    `SMB1` is refused (the name is NT1), `SMB2`, `SMB2_02`, `SMB3_11` and `NT1`
    pass, `hosts alow` prints `Unknown parameter encountered: "hosts alow"`,
    `map to guest = bad usr` is refused. `hosts allow`, `valid users`,
    `interfaces` and `bind interfaces only` are accepted without a word. smbclient
    does not read share sections at debug 3, so a typo in a share parameter
    can slip past it: the lesson says testparm is the real check
  · A refused connection is real: nothing runs on 445, so a client sees
    `NT_STATUS_CONNECTION_REFUSED` and never reaches a password prompt. That
    is a fact about the box with no server, and the cards say so. What a
    client does against a running smbd is never shown
  · `findmnt --verify --tab-file fstab` checks an fstab line without mounting:
    a space inside the options is a parse error (7 fields), a missing mount
    point is `[E] unreachable on boot required target`, even with `nofail`, and a
    repeated target is a warning
  · `ss -tln` runs in the fixed network (net=True). `nc -l` (OpenBSD netcat) is a
    stand-in listener on 445; it is not Samba, and the lesson says so. The
    box's own address is 192.0.2.10, so a connection to it comes from a LAN
    source: a rule `ip saddr 192.0.2.0/24 tcp dport 445 accept` under a drop
    policy lets 192.0.2.10 reach 445 (status 1: refused, nothing listens; 0
    with the stand-in) while 127.0.0.1 times out (124). The rule `ct state
    established,related accept` goes first, or the kernel's own refusal reply is
    dropped too and the LAN probe times out as well (first try: 124 and 124)
  · The mode of a credentials file is real: `install -m600 /dev/null creds`
    makes a 600 file at once; `> file` under umask 022 makes 644

**What stays unproven, and why:** `systemctl enable --now smb nmb` (no systemd
in the box), a reload against a running smbd, `hosts allow` turning a stranger
away (no smbd), `mount -t cifs` (the kernel in the box refuses: `mount error(1):
Operation not permitted`; as ada, mount.cifs is not setuid), smbclient against a
server, and every Windows and macOS address (no such client). Their cards are
mcq and code with the reason printed on them. No lesson shows the output of
smbd, smbpasswd, pdbedit, testparm or mount.cifs.

**Passwords are fixed fakes** (`Fake-Pass-1`). The addresses are 192.0.2.10 for
the server and 198.51.100.7 for a stranger.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

FIXTURES: dict[str, str] = {}

REFUSED = "do_connect: Connection to 127.0.0.1 failed (Error NT_STATUS_CONNECTION_REFUSED)"
CLEAN = "printf '[global]\\n   server min protocol = SMB2\\n' > smb.conf\n"
NOSERVER = ("Nothing in the box runs Samba, so every connection to port 445 ends the same way; "
            "<code>smbclient -s smb.conf</code> reads the file first, the way <code>smbd</code> does. ")
PROBE = 'timeout 2 bash -c "echo > /dev/tcp/$1/445" 2>/dev/null; echo "$1 $?"'

ROUND = dict(id="r16", title="Samba II: start, open, connect, harden",
             src="Guide: Steps 6 and 7, Hardening & cross-platform access; cheatsheet: SAMBA CLIENTS, DAY-TO-DAY",
             mins="25 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r16.comment-value", t="out",
         q=NOSERVER + "In an empty <code>/home/ada</code>, as ada, what does this print? "
           "(<code>head -n 1</code> keeps the first line.)",
         code="cat > smb.conf <<'EOF'\n[global]\n   server min protocol = SMB2   # refuse SMB1\nEOF\n"
              "smbclient -s smb.conf -L 127.0.0.1 -N 2>&1 | head -n 1",
         a="WARNING: Ignoring invalid value 'SMB2 # refuse SMB1' for parameter 'server min protocol'"),
    dict(id="r16.no-server", t="out",
         q=NOSERVER + "The file is clean. As ada, what do these two lines print?",
         code=CLEAN + "smbclient -s smb.conf -L 127.0.0.1 -N 2>&1\necho \"exit $?\"",
         a=REFUSED + "\nexit 1"),
    dict(id="r16.creds-umask", t="out",
         q="As ada, with a default umask of 022, what does this print? "
           "(<code>stat -c '%a %n'</code> prints the octal mode and the name; the brackets run in a subshell.)",
         code="umask 022\n"
              "printf '%s\\n' 'username=lin' 'password=Fake-Pass-1' > a.creds\n"
              "( umask 077; printf '%s\\n' 'username=lin' 'password=Fake-Pass-1' > b.creds )\n"
              "stat -c '%a %n' a.creds b.creds",
         a="644 a.creds\n600 b.creds"),
    dict(id="r16.fstab-space", t="out",
         q="As ada, what does this print? The file <code>fstab</code> holds one line, and "
           "<code>findmnt --verify</code> checks an fstab file without mounting anything.",
         code="printf '%s\\n' '//192.0.2.10/notes /mnt/notes cifs credentials=/home/ada/creds uid=1000 0 0' > fstab\n"
              "findmnt --verify --tab-file fstab 2>&1",
         a="findmnt: fstab: parse error at line 1 -- ignored\n\n1 parse error, 0 errors, 0 warnings"),
    dict(id="r16.fstab-target", t="out",
         q="As ada, in a box that has no <code>/mnt</code> directory, what does this print? The options "
           "include <code>nofail</code>.",
         code="printf '%s\\n' '//192.0.2.10/notes /mnt/notes cifs credentials=/home/ada/creds,uid=1000,_netdev,nofail 0 0' > fstab\n"
              "findmnt --verify --tab-file fstab 2>&1",
         a="/mnt/notes\n   [E] unreachable on boot required target: No such file or directory\n\n"
           "0 parse errors, 1 error, 0 warnings"),
    dict(id="r16.listen-loopback", t="out", as_root=True, net=True,
         q="You are root in the box's own network, address <code>192.0.2.10</code>. "
           "<code>nc -l</code> stands in for a server (it is not Samba). It listens on port 445 on "
           "<code>127.0.0.1</code> only. What does this print? (The first line is the address that "
           "<code>ss</code> shows; the second is the exit status of one connection to "
           "<code>192.0.2.10</code>: 0 connected, 1 refused.)",
         code="(nc -l -s 127.0.0.1 -p 445 > /dev/null 2>&1 &)\nsleep 0.3\n"
              "ss -tln 'sport = :445' | awk 'NR>1 {print $4}'\n"
              "timeout 2 bash -c 'echo > /dev/tcp/192.0.2.10/445' 2>/dev/null; echo $?",
         a="127.0.0.1:445\n1"),
    dict(id="r16.lan-only", t="out", as_root=True, net=True,
         q="You are root in the box's own network, address <code>192.0.2.10</code>. Nothing listens on 445. "
           "The chain has <code>policy drop</code>, accepts replies to open connections, and accepts TCP "
           "port 445 from <code>192.0.2.0/24</code> only. <code>probe ADDR</code> makes one connection to "
           "port 445 and prints the address and the exit status (124 timed out, 1 refused). "
           "What does this print? (A connection to <code>127.0.0.1</code> has source <code>127.0.0.1</code>; "
           "one to <code>192.0.2.10</code> has source <code>192.0.2.10</code>.)",
         code="probe() { " + PROBE + "; }\n"
              "nft add table inet filter\n"
              "nft 'add chain inet filter input { type filter hook input priority 0; policy drop; }'\n"
              "nft add rule inet filter input ct state established,related accept\n"
              "nft add rule inet filter input ip saddr 192.0.2.0/24 tcp dport 445 accept\n"
              "probe 127.0.0.1\nprobe 192.0.2.10",
         a="127.0.0.1 124\n192.0.2.10 1"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r16.smb1-name", t="mcq",
         q="You want <code>smbd</code> to accept no dialect older than SMB2. Which value goes after "
           "<code>server min protocol =</code>?",
         opts=["<code>SMB2</code>", "<code>SMB1</code>", "<code>NT0</code>", "<code>2</code>"], a=0,
         proof=dict(kind="prints",
                    code="for v in SMB2 SMB1; do printf '[global]\\n   server min protocol = %s\\n' $v > smb.conf\n"
                         "echo \"$v: $(smbclient -s smb.conf -L 127.0.0.1 -N 2>&1 | head -n 1)\"; done",
                    text="SMB1: WARNING: Ignoring invalid value 'SMB1' for parameter 'server min protocol'")),
    dict(id="r16.enable-now", t="mcq",
         q="After <code>pacman -S samba</code> and a valid <code>smb.conf</code>, you run "
           "<code>sudo systemctl enable smb nmb</code>. Then <code>ss -tln</code> shows nothing on port 445. "
           "Why?",
         opts=["<code>enable</code> only arranges the start at the next boot; <code>enable --now</code> "
               "also starts the services now",
               "<code>enable</code> starts the services, but <code>ss</code> needs root to see them",
               "nmb must run first, and it has not started",
               "The firewall closed the port when the services started"], a=0,
         unproven="the box runs no systemd, so enable and start cannot be run; the rule is systemd's own"),
    dict(id="r16.reload-restart", t="mcq",
         q="Samba is running. You add <code>hosts allow = 192.0.2.0/24</code> and change "
           "<code>interfaces</code>. After <code>testparm</code> passes, which command is enough?",
         opts=["<code>smbcontrol all reload-config</code> for <code>hosts allow</code>, but "
               "<code>systemctl restart smb</code> for <code>interfaces</code>, because its sockets open at start-up",
               "<code>smbcontrol all reload-config</code> for both",
               "<code>systemctl restart smb</code> for <code>hosts allow</code>, and a reload for "
               "<code>interfaces</code>",
               "Neither: Samba reads <code>smb.conf</code> only at boot"], a=0,
         unproven="a reload needs a running smbd, and the box has none; this is the guide's rule, not a run"),
    dict(id="r16.hosts-allow", t="mcq",
         q="<code>[global]</code> holds <code>hosts allow = 192.0.2.0/24 127.0.0.1</code> and no "
           "<code>hosts deny</code>. A client at <code>198.51.100.7</code> connects with the right "
           "user name and password. What happens?",
         opts=["It is refused before it can log in: an allow list alone excludes every address it does not name",
               "It connects: a correct password beats the network rule",
               "It connects, but sees no shares",
               "It is asked for the password twice, then refused"], a=0,
         unproven="the refusal happens inside a running smbd; the box has none, and the parser accepts the line "
                  "without a word"),
    dict(id="r16.mount-ids", t="mcq",
         q="You mount a share with <code>-o credentials=/etc/samba/creds,uid=1000,gid=1000</code>. "
           "What do <code>uid</code> and <code>gid</code> change?",
         opts=["Who the files appear to belong to on this machine; the server still decides what the "
               "Samba user may do",
               "Which Samba user the server sees",
               "Which user may unmount the share",
               "The permissions that the server enforces"], a=0,
         unproven="the kernel in the box refuses a CIFS mount (mount error(1): Operation not permitted), and "
                  "there is no server to mount"),
    dict(id="r16.address-forms", t="mcq",
         q="The share <code>notes</code> is on <code>192.0.2.10</code>. Which address do you type into the "
           "Finder's Connect to Server box on a Mac?",
         opts=["<code>smb://192.0.2.10/notes</code>", "<code>\\\\192.0.2.10\\notes</code>",
               "<code>//192.0.2.10/notes</code>", "<code>mount -t cifs 192.0.2.10:/notes</code>"], a=0,
         unproven="the box has no Mac or Windows client; each address form is that client's own convention"),

    # ---- code ---------------------------------------------------------------
    dict(id="r16.creds-create", t="code",
         q="As ada, in one command and with no <code>chmod</code>, create an empty file <code>creds</code> "
           "in the current directory that has mode 600 from the first moment it exists.",
         a="install -m600 /dev/null creds",
         test="{a}\nstat -c '%a' creds", expect="600"),
    dict(id="r16.min-line", t="code",
         q="Write the one <code>[global]</code> line that makes smbd refuse SMB1 clients, with no comment "
           "on it. The check puts your line under <code>[global]</code> and runs the parser.",
         a="server min protocol = SMB2",
         test="cat > smb.conf <<'EOF'\n[global]\n{a}\nEOF\nsmbclient -s smb.conf -L 127.0.0.1 -N 2>&1 | head -n 1",
         expect=REFUSED),
    dict(id="r16.mount-cmd", t="code",
         q="As root, mount the share <code>notes</code> from <code>192.0.2.10</code> on "
           "<code>/mnt/notes</code> with the credentials file <code>/etc/samba/creds</code>, and make the "
           "files appear to belong to user and group 1000.",
         a="mount -t cifs //192.0.2.10/notes /mnt/notes -o credentials=/etc/samba/creds,uid=1000,gid=1000",
         test="{a}", expect="mounted",
         unproven="the kernel in the box refuses a CIFS mount, and there is no server to mount"),
])
