"""
ROUND r10 · Packages: pacman and the AUR
Lane B (W5), PLAN-linux-drill.md B4. Source: G § Package management with
pacman & the AUR; C § PACMAN, YAY / AUR.

  · FIXTURES   repo:      /etc/pacman.conf and a local repository, drill, in
                          /srv/repo (Server = file:///srv/repo): libdemo 2.1-3
                          and hello 1.0-1, built with bsdtar and repo-add,
                          and the box's copy of its list (-Sy). Nothing installed
               installed: repo, then hello installed (libdemo as its dependency)
               newer:     installed, then the repository moves on: libdemo
                          3.0-1 (libdemo.so.3), hello 1.1-1 (a new hello.conf),
                          newtool 1.0-1; the box's copy of the list stays old
               aur:       installed, a makepkg.conf, a PKGBUILD in
                          /home/ada/memo, and memo 0.9-1 installed from a file
  · ROUND      16 cards: 7 out, 5 mcq (4 with a proof, 1 unproven), 4 code

**The box runs real pacman, not only -Q.** The plan expected a fake database
and -Q alone. A file:// repository needs no network, so -Sy, -S, -Syu, -R,
-U, -Sc, .pacnew and .pacsave all run; only the keyring and yay do not.

**The fixture turns off the host's alpm hooks.** pacman always reads the
hook folder under the host's /usr, and its hooks (snapshots, initramfs) fail
in the box and stop every transaction. A hook of the same name in HookDir
wins, and a link to /dev/null disables it, so the fixture links one per host
hook. No card may list /etc/pacman.d/hooks: the names are the host's.

**pacman writes ESC[?25l and ESC[?25h (hide and show the cursor) to a
terminal.** The checker strips colour codes only, so every pacman command
whose output a card or lesson shows ends in a pipe or a redirect. The
lesson says why. The engine fix is an item for a W3 session (plan, W5 r10).

**Install Date is the wall clock;** the installed fixture pins it to
2026-01-01 09:00 in the local database. Packages that a card installs
itself are never shown with -Qi.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

_REPO = r"""
mkdir -p /etc/pacman.d/hooks /var/lib/pacman /var/cache/pacman/pkg /var/log /srv/repo /tmp/pkg /tmp/b
for h in /usr/share/libalpm/hooks/*.hook; do ln -s /dev/null /etc/pacman.d/hooks/${h##*/}; done
printf '%s\n' '[options]' 'HookDir = /etc/pacman.d/hooks/' 'Architecture = auto' 'SigLevel = Never' \
  'LocalFileSigLevel = Never' 'DisableSandbox' '' '[drill]' 'Server = file:///srv/repo' > /etc/pacman.conf
pkg() {
  d=$1 n=$2 v=$3; shift 3
  { echo "pkgname = $n"; echo "pkgbase = $n"; echo "pkgver = $v"; echo "pkgdesc = $n, made for the drill"
    echo "builddate = 1767258000"; echo "packager = Drill"; echo "size = 4096"; echo "arch = any"; echo "license = MIT"
    if [ -e $d/etc/$n.conf ]; then echo "backup = etc/$n.conf"; fi
    for x in "$@"; do echo "depend = $x"; done; } > $d/.PKGINFO
  (cd $d && bsdtar --zstd -cf /tmp/pkg/$n-$v-any.pkg.tar.zst .PKGINFO *)
}
lib() { d=/tmp/b/libdemo-$1; mkdir -p $d/opt/libdemo; echo "libdemo $1" > $d/opt/libdemo/libdemo.so.$2; pkg $d libdemo $1; }
hello() {
  d=/tmp/b/hello-$1; mkdir -p $d/opt/hello $d/etc
  printf '#!/bin/sh\n[ -e /opt/libdemo/libdemo.so.%s ] || { echo "hello: error while loading shared libraries: libdemo.so.%s: cannot open shared object file: No such file or directory"; exit 127; }\necho "hello %s"\n' $2 $2 $1 > $d/opt/hello/hello
  chmod 755 $d/opt/hello/hello; printf "$3" > $d/etc/hello.conf; v=$1; shift 3; pkg $d hello $v "$@"
}
publish() {
  for f in "$@"; do cp /tmp/pkg/$f-any.pkg.tar.zst /srv/repo/; repo-add -q /srv/repo/drill.db.tar.gz /srv/repo/$f-any.pkg.tar.zst; done
}
lib 2.1-3 2
hello 1.0-1 2 'greeting = hi\n' libdemo
publish libdemo-2.1-3 hello-1.0-1
pacman -Sy > /dev/null 2>&1
"""

_INSTALL = r"""
pacman -S --noconfirm hello > /dev/null 2>&1
sed -i '/%INSTALLDATE%/{n;s/.*/1767258000/}' /var/lib/pacman/local/*/desc
"""

# The repository's new list is dated 2026-02-01 and the box's copy 2026-01-01
# (the pin), so -Sy sees a newer list and fetches it.
_NEWER = r"""
lib 3.0-1 3
hello 1.1-1 3 'greeting = hi\ncolour = auto\n' 'libdemo>=3.0'
mkdir -p /tmp/b/newtool/opt/newtool && echo newtool > /tmp/b/newtool/opt/newtool/newtool
pkg /tmp/b/newtool newtool 1.0-1 'libdemo>=3.0'
publish libdemo-3.0-1 hello-1.1-1 newtool-1.0-1
touch -h -d '2026-02-01 09:00' /srv/repo/drill.db /srv/repo/drill.db.tar.gz
"""

_AUR = r"""
printf '%s\n' 'CARCH="x86_64"' 'CHOST="x86_64-pc-linux-gnu"' 'BUILDENV=(!distcc !color !ccache !check !sign)' \
  'OPTIONS=(!strip !docs !libtool !staticlibs emptydirs !zipman purge !debug !lto)' 'INTEGRITY_CHECK=(sha256)' \
  "PKGEXT='.pkg.tar.zst'" "SRCEXT='.src.tar.gz'" 'COMPRESSZST=(zstd -c -T0 -)' > /etc/makepkg.conf
mkdir -p /home/ada/memo
cat > /home/ada/memo/PKGBUILD <<'EOF'
pkgname=memo
pkgver=0.9
pkgrel=1
pkgdesc="memo, made for the drill"
arch=(any)
license=(MIT)
echo "this ran when the PKGBUILD was read" >> "$HOME/side-effect.txt"

package() {
  mkdir -p "$pkgdir/opt/memo"
  echo 'echo memo 0.9' > "$pkgdir/opt/memo/memo"
}
EOF
chown -R ada:ada /home/ada/memo
mkdir -p /tmp/b/memo/opt/memo && echo 'echo memo 0.9' > /tmp/b/memo/opt/memo/memo
pkg /tmp/b/memo memo 0.9-1
pacman -U --noconfirm /tmp/pkg/memo-0.9-1-any.pkg.tar.zst > /dev/null 2>&1
sed -i '/%INSTALLDATE%/{n;s/.*/1767258000/}' /var/lib/pacman/local/*/desc
"""

FIXTURES = {
    "repo": _REPO,
    "installed": _REPO + _INSTALL,
    "newer": _REPO + _INSTALL + _NEWER,
    "aur": _REPO + _INSTALL + _AUR,
}

INSTALLED = ("The box's repository <code>drill</code> holds <code>hello 1.0-1</code>, which depends on "
             "<code>libdemo 2.1-3</code>. You installed hello with <code>pacman -S hello</code>. ")
NEWER = ("hello 1.0-1 and libdemo 2.1-3 are installed. Since your last <code>-Sy</code>, the repository gained "
         "libdemo 3.0-1 (its library file is now <code>libdemo.so.3</code>, not <code>.so.2</code>), hello 1.1-1 "
         "(built for it) and newtool 1.0-1 (needs libdemo 3.0 or later). ")
MEMO = ("<code>~/memo/PKGBUILD</code> is the recipe for <code>memo</code>. Above its <code>package()</code> "
        "function, outside it, is the line <code>echo \"this ran when the PKGBUILD was read\" &gt;&gt; "
        "\"$HOME/side-effect.txt\"</code>. ")

ROUND = dict(id="r10", title="Packages: pacman and the AUR",
             src="Guide: Package management with pacman & the AUR; cheatsheet: PACMAN, YAY / AUR",
             mins="30 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r10.qi-reason", t="out", fx="installed",
         q=INSTALLED + "As ada, what does this print?",
         code="pacman -Qi libdemo | grep -E '^(Required By|Install Reason)'",
         a="Required By     : hello\nInstall Reason  : Installed as a dependency for another package"),
    dict(id="r10.partial-break", t="out", as_root=True, fx="newer",
         q=NEWER + "hello is a program that loads <code>libdemo.so.2</code>. As root, what does this print?",
         code="pacman -Sy > /dev/null\npacman -S --noconfirm newtool > /dev/null 2>&1\n/opt/hello/hello",
         a="hello: error while loading shared libraries: libdemo.so.2: cannot open shared object file: "
           "No such file or directory"),
    dict(id="r10.pacnew", t="out", as_root=True, fx="newer",
         q=NEWER + "hello 1.1-1 ships a new default <code>/etc/hello.conf</code>, a config file in its label. "
           "As root, what does this print?",
         code="echo 'greeting = hello there' > /etc/hello.conf\npacman -Syu --noconfirm > /dev/null 2>&1\n"
              "ls /etc/hello.conf*",
         a="/etc/hello.conf  /etc/hello.conf.pacnew"),
    dict(id="r10.vercmp", t="out",
         q="<code>vercmp a b</code> prints <code>-1</code> when pacman ranks a older than b, <code>0</code> "
           "for the same, <code>1</code> for newer. What does this print?",
         code="vercmp 1.10-1 1.9-1\nvercmp 1.0rc1-1 1.0-1\nvercmp 2:4.25.0-1 4.26.0-1",
         a="1\n-1\n1"),
    dict(id="r10.cache-two", t="out", as_root=True, fx="newer",
         q=NEWER + "The cache held only the files for 1.0-1 and 2.1-3. As root, what does this print?",
         code="pacman -Syu --noconfirm > /dev/null 2>&1\nls /var/cache/pacman/pkg | grep hello",
         a="hello-1.0-1-any.pkg.tar.zst\nhello-1.1-1-any.pkg.tar.zst"),
    dict(id="r10.makepkg-root", t="out", as_root=True, fx="aur",
         q=MEMO + "As root, in <code>/home/ada</code>, what does this print?",
         code="cd memo\nmakepkg",
         a="==> ERROR: Running makepkg as root is not allowed as it can cause permanent,\n"
           "catastrophic damage to your system."),
    dict(id="r10.printsrcinfo", t="out", fx="aur",
         q=MEMO + "<code>--printsrcinfo</code> prints the recipe's fields and builds nothing. As ada, in "
           "<code>/home/ada</code>, where only <code>memo</code> exists, what does this print?",
         code="cd memo\nmakepkg --printsrcinfo | grep pkgver\nls ~",
         a="\tpkgver = 0.9\nmemo  side-effect.txt"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r10.not-root", t="mcq", fx="repo",
         q="ada types <code>pacman -S hello</code>, with no <code>sudo</code>. What happens?",
         opts=["pacman stops: installing needs root",
               "pacman installs hello into ada's home only",
               "pacman asks for ada's password, as sudo does",
               "pacman downloads hello and waits for root to install it"], a=0,
         proof=dict(kind="prints", code="pacman -S hello",
                    text="error: you cannot perform this operation unless you are root.")),
    dict(id="r10.syu-install", t="mcq", as_root=True, fx="newer",
         q=NEWER + "You want newtool. Which command is right?",
         opts=["<code>pacman -Syu newtool</code>", "<code>pacman -Sy newtool</code>",
               "<code>pacman -S newtool</code>, then <code>pacman -Sy</code>",
               "<code>pacman -Sy</code>, then <code>pacman -S newtool</code>"], a=0,
         proof=dict(kind="prints", code="pacman -Syu --noconfirm newtool > /dev/null 2>&1\n/opt/hello/hello",
                    text="hello 1.1-1")),
    dict(id="r10.orphan", t="mcq", as_root=True, fx="installed",
         q=INSTALLED + "You remove it with <code>pacman -R hello</code>. What does <code>pacman -Qdtq</code> list?",
         opts=["<code>libdemo</code>: a dependency that nothing needs now",
               "Nothing: <code>-R</code> removed libdemo with hello",
               "<code>hello</code>: it is still in the database",
               "Nothing: libdemo became explicitly installed"], a=0,
         proof=dict(kind="prints", code="pacman -R --noconfirm hello > /dev/null\npacman -Qdtq", text="libdemo")),
    dict(id="r10.rns-n", t="mcq", as_root=True, fx="installed",
         q=INSTALLED + "You changed <code>/etc/hello.conf</code>, a config file in hello's label. What does the "
           "<code>n</code> in <code>pacman -Rns hello</code> change?",
         opts=["Your changed <code>/etc/hello.conf</code> is deleted too, with no <code>.pacsave</code> left",
               "Dependencies that nothing needs now are removed too",
               "pacman does not ask before it removes",
               "Nothing is removed: <code>n</code> is a dry run"], a=0,
         proof=dict(kind="prints",
                    code="echo 'greeting = hello there' > /etc/hello.conf\n"
                         "pacman -Rn --noconfirm hello > /dev/null 2>&1\nls /etc/hello.conf*",
                    text="ls: cannot access '/etc/hello.conf*': No such file or directory")),
    dict(id="r10.keyring", t="mcq",
         q="After four months away, <code>sudo pacman -Syu</code> stops with <code>invalid or corrupted package "
           "(PGP signature)</code>. What do you type first?",
         opts=["<code>sudo pacman -Sy archlinux-keyring</code>, then <code>sudo pacman -Su</code>",
               "<code>sudo pacman -Syu --noconfirm</code>, to skip the check",
               "<code>sudo pacman -Scc</code>, then <code>sudo pacman -Syu</code>",
               "Set <code>SigLevel = Never</code> in <code>/etc/pacman.conf</code>"], a=0,
         unproven="the box has no network and no Arch keyring"),

    # ---- code ---------------------------------------------------------------
    dict(id="r10.owner", t="code", fx="installed",
         q=INSTALLED + "As ada, ask pacman which package put the file <code>/opt/hello/hello</code> there.",
         a="pacman -Qo /opt/hello/hello", test="{a} | cat",
         expect="/opt/hello/hello is owned by hello 1.0-1"),
    dict(id="r10.full-upgrade", t="code", as_root=True, fx="newer",
         q=NEWER + "You are root. Bring every installed package up to date, the one safe way.",
         a="pacman -Syu", test="{a} --noconfirm > /dev/null 2>&1\npacman -Q | cat\n/opt/hello/hello",
         expect="hello 1.1-1\nlibdemo 3.0-1\nhello 1.1-1"),
    dict(id="r10.remove-orphans", t="code", as_root=True, fx="installed",
         q=INSTALLED + "You removed hello with a plain <code>pacman -R hello</code>. You are root. In one line, "
           "remove every orphan, with its config files.",
         a="pacman -Rns $(pacman -Qdtq)",
         test="pacman -R --noconfirm hello > /dev/null 2>&1\n{a} --noconfirm > /dev/null 2>&1\npacman -Qq | wc -l",
         expect="0"),
    dict(id="r10.downgrade", t="code", as_root=True, fx="newer",
         q=NEWER + "You ran <code>pacman -Syu</code>, and hello 1.1-1 breaks your work. You are root. In one "
           "command, go back to hello 1.0-1 and libdemo 2.1-3 from the files in "
           "<code>/var/cache/pacman/pkg</code> (names: <code>hello-1.0-1-any.pkg.tar.zst</code>, "
           "<code>libdemo-2.1-3-any.pkg.tar.zst</code>).",
         a="pacman -U /var/cache/pacman/pkg/hello-1.0-1-any.pkg.tar.zst "
           "/var/cache/pacman/pkg/libdemo-2.1-3-any.pkg.tar.zst",
         test="pacman -Syu --noconfirm > /dev/null 2>&1\n{a} --noconfirm > /dev/null 2>&1\n/opt/hello/hello",
         expect="hello 1.0-1"),
])
