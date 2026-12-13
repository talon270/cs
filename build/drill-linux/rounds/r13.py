"""
ROUND r13 · Networking: addresses, routes, names, ports
Lane A (W4), PLAN-linux-drill.md B4. Source: G § Networking basics;
C § NETWORKING. Every item and every sentence is new; the sources give the
commands, the box gives the output.

  · FIXTURES   names: /etc/hosts, /etc/nsswitch.conf and /etc/resolv.conf,
               which the box does not have. Written as root, before the card
  · ROUND      14 cards: 8 out, 3 mcq (2 with a proof, 1 unproven), 3 code

**The box has a network of one card.** Spike 4 held: with `net`, the box has
`lo` and a dummy `eth0` at `192.0.2.10/24`, MAC `02:00:00:00:00:0a`, so
`ip -br addr`, `ip route`, `ip route get`, `ss` and `nc` print the same every
run. Nothing else is there: no gateway, no second machine, no DNS server.

What this round's spike found beyond spike 4 (each run twice, identical):

  · A dummy link reads `UNKNOWN`, never `UP`, for the link and for `lo`; the
    flags still say `UP,LOWER_UP`. A card that shows state says so.
  · ada cannot change the network: `ip addr add` as ada prints "RTNETLINK
    answers: Operation not permitted". Cards that change it say `as_root`.
  · ping needs `as_root` too (ada has no raw socket: "missing cap_net_raw+p").
    As root it answers from the box's own address and is silent on any other,
    192.0.2.99 included. No card prints a ping time.
  · `ip route get` ends with `uid 0` and a `cache` line; cards cut the first
    line to five fields with awk, so the uid is never shown.
  · `nc -l` takes one connection and exits, so a listener card reads `ss`
    before it connects. ada's `nc -l -p 445` prints "nc: Permission denied":
    a port below 1024 needs root.
  · The box has no /etc/hosts, resolv.conf or nsswitch.conf; the `names`
    fixture writes them. `getent hosts` answers from the hosts file; a name
    it does not hold exits 2. `dig` ignores the hosts file: with a
    nameserver at 192.0.2.53 and no server there, `dig +timeout=1 +tries=1`
    prints ";; no servers could be reached", status 9.
  · `getent services` printed nothing for a hand-made /etc/services line, so
    no card teaches the services file.
  · `ifconfig`, `netstat` and `arp` are not in the box, `hostnamectl` and
    `resolvectl` are, but need systemd, so they and `nmcli` are never run.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
r13.persist is unproven: a reboot is not something the box can do.
"""
from __future__ import annotations

FIXTURES: dict[str, str] = {
    "names": (
        "printf '127.0.0.1 localhost\\n192.0.2.20 files.lab files\\n198.51.100.5 web.lab\\n' > /etc/hosts\n"
        "printf 'hosts: files dns\\n' > /etc/nsswitch.conf\n"
        "printf 'nameserver 192.0.2.53\\n' > /etc/resolv.conf\n"
    ),
}

BOX = "In the box, as ada, with its one network card <code>eth0</code>: "
ROOT = "In the box, as root, with its one network card <code>eth0</code> at <code>192.0.2.10/24</code>: "

ROUND = dict(id="r13", title="Networking: addresses, routes, names, ports",
             src="Guide: Networking basics; cheatsheet: NETWORKING",
             mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r13.brief-addr", t="out", net=True,
         q=BOX + "what does this print?",
         code="ip -4 -br addr",
         a="lo               UNKNOWN        127.0.0.1/8\neth0             UNKNOWN        192.0.2.10/24"),
    dict(id="r13.route-get", t="out", net=True, as_root=True,
         q=ROOT + "a default gateway is set first. For each address, which way does the kernel send a packet? "
           "(<code>awk</code> keeps the first five fields of the first line.)",
         code="ip route add default via 192.0.2.1\n"
              "ip route get 192.0.2.50 | head -1 | awk '{print $1,$2,$3,$4,$5}'\n"
              "ip route get 198.51.100.7 | head -1 | awk '{print $1,$2,$3,$4,$5}'",
         a="192.0.2.50 dev eth0 src 192.0.2.10\n198.51.100.7 via 192.0.2.1 dev eth0"),
    dict(id="r13.down-state", t="out", net=True, as_root=True,
         q=ROOT + "what does this print? The address stays on the card.",
         code="ip link set eth0 down\nip -br addr show eth0",
         a="eth0             DOWN           192.0.2.10/24"),
    dict(id="r13.hosts-file", t="out", fx="names",
         q="The box's <code>/etc/hosts</code> holds <code>192.0.2.20 files.lab files</code>. As ada, what does this print?",
         code="getent hosts files",
         a="192.0.2.20      files.lab files"),
    dict(id="r13.miss-status", t="out", fx="names",
         q="No file or server in the box knows the name <code>nope</code>. As ada, what does this print?",
         code="getent hosts nope\necho \"status $?\"",
         a="status 2"),
    dict(id="r13.listening", t="out", net=True,
         q=BOX + "a listener starts on port 4455. What does <code>ss</code> show for it? (<code>-H</code> drops "
           "the heading; <code>awk</code> keeps the state and the local address.)",
         code="nc -l -p 4455 &\nsleep 0.3\nss -H -tln | awk '{print $1, $4}'",
         a="LISTEN 0.0.0.0:4455"),
    dict(id="r13.refused", t="out", net=True,
         q=BOX + "nothing listens on port 4456. What does this print?",
         code="nc -zv 192.0.2.10 4456\necho \"status $?\"",
         a="nc: connect to 192.0.2.10 port 4456 (tcp) failed: Connection refused\nstatus 1"),
    dict(id="r13.low-port", t="out", net=True,
         q=BOX + "ada tries to listen on 445, the port SMB uses. What does this print?",
         code="nc -l -p 445\necho \"status $?\"",
         a="nc: Permission denied\nstatus 1"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r13.dig-hosts", t="mcq",
         q="<code>/etc/hosts</code> maps <code>files.lab</code> to <code>192.0.2.20</code>, and "
           "<code>getent hosts files.lab</code> prints it. What does <code>dig +short files.lab</code> do?",
         opts=["It asks only the DNS server in <code>resolv.conf</code>, so the hosts file does not help it",
               "It prints <code>192.0.2.20</code> too: every lookup tool reads the hosts file",
               "It reads the hosts file first, then asks the server if the name is missing",
               "It refuses to run unless you are root"], a=0,
         proof=dict(kind="prints", fx="names", net=True, as_root=True,
                    code="dig +short +timeout=1 +tries=1 files.lab",
                    text=";; no servers could be reached")),
    dict(id="r13.prefix-route", t="mcq",
         q="An interface gets the address <code>198.51.100.4/24</code>. Which route does the kernel add for it at once?",
         opts=["<code>198.51.100.0/24 dev eth0</code>: every address starting <code>198.51.100.</code> is reached directly",
               "<code>198.51.100.4/32 dev eth0</code>: only the address itself",
               "<code>default via 198.51.100.1</code>: the kernel guesses a gateway",
               "None: a route exists only after you add one by hand"], a=0,
         proof=dict(kind="prints", net=True, as_root=True,
                    code="ip addr del 192.0.2.10/24 dev eth0\nip addr add 198.51.100.4/24 dev eth0\nip route",
                    text="198.51.100.0/24 dev eth0 proto kernel scope link src 198.51.100.4")),
    dict(id="r13.persist", t="mcq",
         unproven="a reboot is not something the box can do, and it has no NetworkManager or networkd to keep a setting",
         q="You run <code>sudo ip addr add 192.0.2.50/24 dev enp3s0</code> on a server. What happens at the next reboot?",
         opts=["The address is gone: <code>ip</code> changes the running kernel only, so a setting that must stay "
               "goes in NetworkManager or a networkd file",
               "It stays: the kernel writes every address to disk",
               "It stays, and NetworkManager adds a route for it",
               "The machine refuses to boot with two addresses"], a=0),

    # ---- code ---------------------------------------------------------------
    dict(id="r13.add-addr", t="code", net=True, as_root=True,
         q="Give <code>eth0</code> a second address, <code>198.51.100.4/24</code>, in one command.",
         a="ip addr add 198.51.100.4/24 dev eth0",
         test="{a}\nip -4 -o addr show eth0 | wc -l", expect="2"),
    dict(id="r13.set-gateway", t="code", net=True, as_root=True,
         q="Make <code>192.0.2.1</code> the default gateway, in one command.",
         a="ip route add default via 192.0.2.1",
         test="{a}\nip route show default", expect="default via 192.0.2.1 dev eth0"),
    dict(id="r13.list-listen", t="code", net=True,
         q="A program listens on TCP port 4455. List the listening TCP sockets with numbers, not names, "
           "in one command.",
         a="ss -tln",
         test="nc -l -p 4455 &\nsleep 0.3\n{a} | tail -1 | awk '{print $1, $4}'", expect="LISTEN 0.0.0.0:4455"),
])
