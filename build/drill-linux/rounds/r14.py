"""
ROUND r14 · The firewall
Lane B (W5), PLAN-linux-drill.md B4. Source: G § Step 7 (Open the firewall);
C § FIREWALL; A8.

  · FIXTURES   fw:      table inet filter, with an input chain that hooks
                        packets arriving at the box and drops everything
                        (policy drop). No rules in it
               fwrules: fw, then three rules: tcp 22, tcp 445 and udp 137
  · ROUND      10 cards: 4 out, 3 mcq (1 with a proof, 2 unproven), 3 code
               (2 proven, 1 unproven)

**The W3 spike held: nft runs in the box.** The box's own network namespace
is empty, and root there (as_root=True, net=True) can load a ruleset with
`nft -f` and read it back with `nft list ruleset`. I ran 11 things in the box
twice before writing a card: `nft -c -f` (syntax check, exit 0, and exit 1 for
junk), `nft -f`, `list ruleset`, `list chain`, `-a list` (handles), `add rule`,
`insert rule`, `flush chain`, `flush ruleset`, `list tables`. All were
identical on both runs. A normal user (ada) cannot: `netlink: Error: cache
initialization failed: Operation not permitted`, so every proven card is
as_root. A packet really is dropped: a bash /dev/tcp connect to 127.0.0.1:445
prints 124 (timeout kills it) under `drop` and 1 (refused) under `reject` or
with no rule. That is the guide's own timeout-versus-refused test.

**What stays unproven, and why:** ufw and firewalld write rules through their
own services at boot or on `enable`, and the box runs no systemd; the SMB port
list is a fact about protocols, not about this box's kernel. Those cards are
mcq and code with the reason printed on them.

**Documentation addresses only.** The LAN is 192.0.2.0/24 (RFC 5737). The
loopback probe uses 127.0.0.1, which every machine has and no card prints.
The counters (`counter packets 2`) depend on SYN retries and are never shown.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

_FW = r"""
nft add table inet filter
nft 'add chain inet filter input { type filter hook input priority 0; policy drop; }'
"""

FIXTURES = {
    "fw": _FW,
    "fwrules": _FW + r"""
nft add rule inet filter input tcp dport 22 accept
nft add rule inet filter input tcp dport 445 accept
nft add rule inet filter input udp dport 137 accept
""",
}

PROBE = "timeout 2 bash -c 'echo > /dev/tcp/127.0.0.1/445' 2>/dev/null; echo $?"
BOX = ("You are root in the box's own empty network, so nft can load rules. Nothing listens on port 445. "
       "<code>timeout 2 bash -c 'echo &gt; /dev/tcp/127.0.0.1/445'</code> tries one connection to port 445 and "
       "<code>$?</code> is <code>124</code> if the 2 seconds run out and <code>1</code> if the connection is refused. ")
CHAIN = ("nft add table inet filter\n"
         "nft 'add chain inet filter input { type filter hook input priority 0; policy accept; }'\n")

ROUND = dict(id="r14", title="The firewall",
             src="Guide: Step 7, Open the firewall; cheatsheet: FIREWALL", mins="20 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r14.drop-wait", t="out", as_root=True, net=True,
         q=BOX + "What does this print?",
         code=CHAIN + "nft add rule inet filter input tcp dport 445 drop\n" + PROBE,
         a="124"),
    dict(id="r14.first-match", t="out", as_root=True, net=True,
         q=BOX + "The chain holds a drop rule for port 445, then, added after it, an accept rule for port 445. "
           "What does this print?",
         code=CHAIN + "nft add rule inet filter input tcp dport 445 drop\n"
              "nft add rule inet filter input tcp dport 445 accept\n" + PROBE,
         a="124"),
    dict(id="r14.insert-order", t="out", as_root=True, net=True, fx="fw",
         q="The input chain exists and is empty. As root, what does this print? "
           "(<code>grep -o</code> keeps only the part of each line that matches.)",
         code="nft add rule inet filter input tcp dport 80 accept\n"
              "nft add rule inet filter input tcp dport 445 accept\n"
              "nft insert rule inet filter input tcp dport 22 accept\n"
              "nft list chain inet filter input | grep -o 'tcp dport.*'",
         a="tcp dport 22 accept\ntcp dport 80 accept\ntcp dport 445 accept"),
    dict(id="r14.load-twice", t="out", as_root=True, net=True,
         q="The file <code>/tmp/fw.nft</code> holds a table with one chain and one rule, "
           "<code>tcp dport 445 accept</code>, and no <code>flush ruleset</code> line. "
           "As root, you load it twice. What does this print?",
         code="cat > /tmp/fw.nft <<'EOF'\ntable inet filter {\n  chain input {\n"
              "    type filter hook input priority 0; policy drop;\n    tcp dport 445 accept\n  }\n}\nEOF\n"
              "nft -f /tmp/fw.nft\nnft -f /tmp/fw.nft\n"
              "nft list chain inet filter input | grep -c 'dport 445'",
         a="2"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r14.lockout", t="mcq", as_root=True, net=True,
         q="You are logged in over SSH. You add a chain on the input hook with <code>policy drop</code> and "
           "no rules in it. What happens to your session?",
         opts=["It freezes: every packet that reaches the machine is dropped, including the replies "
               "of your open session",
               "It stays open: a drop policy affects only new connections",
               "It closes with a message from the firewall",
               "It stays open until you log out, and then you cannot log in again"], a=0,
         proof=dict(kind="prints",
                    code=CHAIN.replace("policy accept", "policy drop") + PROBE,
                    text="124")),
    dict(id="r14.smb-ports", t="mcq",
         q="A modern Windows 11 client connects to your Samba share by name or address. Which firewall rule "
           "is the one it needs?",
         opts=["TCP 445", "UDP 137 and 138", "TCP 139 only", "UDP 3702 and TCP 5357"], a=0,
         unproven="which port a protocol uses is a fact about SMB, not about this box's kernel; "
                  "the box runs no Samba server to connect to"),
    dict(id="r14.ufw-enable", t="mcq",
         q="You run <code>sudo ufw allow from 192.0.2.0/24 to any app CIFS</code> and then check from a "
           "client. Nothing changed: the port is still closed. Which line explains it?",
         opts=["ufw was never switched on, so no rule is loaded; <code>ufw enable</code> loads them",
               "ufw needs a reboot before the first rule works",
               "app CIFS opens only UDP, never TCP",
               "ufw rules apply to outgoing packets only"], a=0,
         unproven="ufw loads its rules through its own service and iptables at <code>enable</code>; the box runs "
                  "no systemd and no ufw"),

    # ---- code ---------------------------------------------------------------
    dict(id="r14.lan-445", t="code", as_root=True, net=True, fx="fw",
         q="The chain <code>input</code> in table <code>inet filter</code> exists. As root, in one command, "
           "append a rule that accepts TCP port 445 from the LAN <code>192.0.2.0/24</code> only.",
         a="nft add rule inet filter input ip saddr 192.0.2.0/24 tcp dport 445 accept",
         test="{a}\nnft list chain inet filter input | grep -o 'ip saddr.*'",
         expect="ip saddr 192.0.2.0/24 tcp dport 445 accept"),
    dict(id="r14.base-chain", t="code", as_root=True, net=True,
         q="The table <code>inet filter</code> exists. As root, in one command, add a chain "
           "<code>input</code> that hooks incoming packets (priority 0) and drops by default. "
           "Quote anything with a <code>;</code> or braces.",
         a="nft 'add chain inet filter input { type filter hook input priority 0; policy drop; }'",
         test="nft add table inet filter\n{a}\n"
              "nft list chain inet filter input | grep -o 'policy.*'",
         expect="policy drop;"),
    dict(id="r14.ufw-allow", t="code",
         q="Allow Samba's ports with ufw, from the LAN <code>192.0.2.0/24</code> only, using the profile "
           "name that plain Arch ships.",
         a="sudo ufw allow from 192.0.2.0/24 to any app CIFS", test="{a}", expect="Rule added",
         unproven="ufw needs its own service and iptables; the box runs neither"),
])
