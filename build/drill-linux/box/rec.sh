# BOX · REC (PLAN-linux-drill.md A2, decision 2)
# Sourced through BASH_ENV by the shell that runs a card or a lesson cell, so
# the card's own line numbers stay its own. Before each command:
#   · pin     asks the root side, through /run/pin.req, to set every file
#             changed so far to 2026-01-01 09:00, and waits for /run/pin.ack;
#             the card runs as ada, who cannot set the time on a file
#             another user owns
#   · frame   in a step cell only: "@@ <line><TAB><command>", then a listing
#             of the current directory as it stands before the command runs
# Commands that start with __ are the box's own and are never recorded.
# __cell NAME STEPS BASE marks where a lesson cell starts: \036NAME on its own
# line, then frames on or off, and line numbers counted from BASE.
__pin() { printf '\n' > /run/pin.req; read -r _ < /run/pin.ack; }
__list() { ls -lA --time-style='+%b %e %H:%M' | grep -v '^total '; }
__dbg() {
  case $2 in __*) return ;; esac
  __pin
  if [ -n "${__steps-}" ]; then printf '@@ %d\t%s\n' "$(( $1 - __base ))" "$2"; __list; fi
}
__cell() {
  if [ -n "${__steps-}" ]; then __pin; printf '@@ end\n'; __list; fi
  printf '\036%s\n' "$1"; __steps=$2; __base=$3
}
# No EXIT trap: the DEBUG trap fires inside it with a stale BASH_COMMAND and
# records a frame that never ran. The checker ends every card with __cell end.
__steps=; __base=0
trap '__dbg "$LINENO" "$BASH_COMMAND"' DEBUG
