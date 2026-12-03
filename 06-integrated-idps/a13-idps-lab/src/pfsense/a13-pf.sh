#!/bin/sh
set -eu
set -f
umask 077
STATE=/conf/a13-response
TABLE=A13_AUTO_BLOCK
if [ "${1:-}" != '--locked' ]; then
    if [ "${1:-}" = '--reconcile' ]; then cmd=reconcile; origin=local
    else cmd=${SSH_ORIGINAL_COMMAND:-status}; origin=remote; fi
    exec /usr/bin/lockf -t 5 /var/run/a13-pf.lock /root/a13-pf.sh --locked "$cmd" "$origin"
fi
cmd=$2
origin=$3
set -- $cmd
verb=${1:-}
valid_ip() {
    ip=$1
    [ "${ip%.*}" = '192.168.10' ] || return 1
    last=${ip##*.}
    case "$last" in ''|*[!0-9]*) return 1 ;; esac
    [ "$last" -ge 2 ] && [ "$last" -le 254 ]
}
fail() { echo 'A13_RESPONSE_FAILED' >&2; exit 64; }
case "$verb" in
  status) [ "$#" -eq 1 ] || fail ;;
  add)
    [ "$#" -eq 3 ] || fail
    valid_ip "$2" || fail
    case "$3" in ''|*[!0-9]*) fail ;; esac
    [ "$3" -ge 30 ] && [ "$3" -le 900 ] || fail ;;
  del) [ "$#" -eq 2 ] || fail; valid_ip "$2" || fail ;;
  reconcile) [ "$origin" = local ] && [ "$#" -eq 1 ] || fail ;;
  *) fail ;;
esac
set +f
mkdir -p "$STATE"
now=$(date +%s)
if [ "$verb" = add ]; then
    expiry=$((now + $3))
    printf '%s\n' "$expiry" > "$STATE/$2.tmp"
    mv "$STATE/$2.tmp" "$STATE/$2"
    /sbin/pfctl -t "$TABLE" -T add "$2" >/dev/null 2>&1 || fail
    /sbin/pfctl -k "$2" -k 192.168.20.10 >/dev/null 2>&1 || fail
    logger -t a13-response "action=add src=$2 target=192.168.20.10 until=$expiry"
fi
if [ "$verb" = del ]; then
    /sbin/pfctl -t "$TABLE" -T delete "$2" >/dev/null 2>&1 || fail
    rm -f "$STATE/$2"
    logger -t a13-response "action=rollback src=$2"
fi
for f in "$STATE"/192.168.10.*; do
    [ -f "$f" ] || continue
    src=${f##*/}
    valid_ip "$src" || continue
    until=$(cat "$f")
    case "$until" in ''|*[!0-9]*) fail ;; esac
    if [ "$until" -le "$now" ]; then
        /sbin/pfctl -t "$TABLE" -T delete "$src" >/dev/null 2>&1 || fail
        rm -f "$f"
        logger -t a13-response "action=ttl_rollback src=$src"
    else
        /sbin/pfctl -t "$TABLE" -T add "$src" >/dev/null 2>&1 || fail
    fi
done
/sbin/pfctl -t "$TABLE" -T show || fail
echo A13_PF_STATUS_OK
