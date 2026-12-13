# BOX · INIT (PLAN-linux-drill.md A1, A2, A8)
# Runs as root inside the box, then hands the card to ada (or keeps root).
#   $1  user | root      who runs /run/box/card.sh
#   $2  0 | 1            net: the fixed eth0 (02:00:00:00:00:0a, 192.0.2.10/24)
# Exit 125 with a message on stderr means the box itself failed, not the card.
touch -d '5 seconds ago' /run/t0
# A writable /etc, so useradd and usermod work (r05). shadow's last-change field
# is day 20454, 2026-01-01: useradd writes today's day number for a new user.
cp /run/box/passwd /run/box/group /run/box/shadow /run/box/gshadow /run/box/login.defs /etc/ \
  && chmod 644 /etc/passwd /etc/group /etc/login.defs && chmod 600 /etc/shadow /etc/gshadow \
  || { echo "box: /etc" >&2; exit 125; }
mkdir -p /root /home/lin /srv /var/spool/mail && chmod 700 /root
chown ada:ada /home/ada && chmod 700 /home/ada && chown lin:lin /home/lin && chmod 700 /home/lin \
  || { echo "box: homes" >&2; exit 125; }
if [ "$2" = 1 ]; then
  { ip link add eth0 address 02:00:00:00:00:0a type dummy && ip addr add 192.0.2.10/24 dev eth0 \
    && ip link set eth0 up; } || { echo "box: eth0" >&2; exit 125; }
fi
pin() {
  find / -maxdepth 1 -newer /run/t0 -exec touch -h -d '2026-01-01 09:00' {} + 2>/dev/null
  find /home /tmp /etc /root /srv /var -newer /run/t0 -exec touch -h -d '2026-01-01 09:00' {} + 2>/dev/null
}
if [ -s /run/box/fx.sh ]; then
  ( cd /home/ada && HOME=/root bash /run/box/fx.sh ) >&2 || { echo "box: fixture failed" >&2; exit 125; }
fi
pin
mkfifo -m 622 /run/pin.req && mkfifo -m 644 /run/pin.ack || { echo "box: fifo" >&2; exit 125; }
( while read -r _ < /run/pin.req; do pin; printf '\n' > /run/pin.ack; done ) &
# BASH_ENV only on the card's shell, so stty's shell records nothing.
run='stty cols 80 rows 24; BASH_ENV=/run/box/rec.sh exec bash /run/box/card.sh'
# --init-groups for root too: it drops the host group that leaks in as 65534 (spike 1b).
if [ "$1" = root ]; then
  setpriv --reuid 0 --regid 0 --init-groups \
    env HOME=/root USER=root LOGNAME=root script -qec "$run" /dev/null < /dev/null
else
  setpriv --reuid 1000 --regid 1000 --init-groups \
    env HOME=/home/ada USER=ada LOGNAME=ada script -qec "$run" /dev/null < /dev/null
fi
