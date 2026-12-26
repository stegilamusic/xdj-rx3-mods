#!/bin/bash
# SPDX-License-Identifier: MPL-2.0
# The mod on a test copy of the XDJ-RX3 emulator, on Linux or in WSL, as root. See README.md here.
#   run.sh start [module,module...]   build the mod, lay it out, start the console on port 4481
#   run.sh stop
# RX3DEV is the folder of the test copy (/root/rx3dev), RX3DEV_PORT its port.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export RX3DEV=${RX3DEV:-/root/rx3dev} RX3DEV_PORT=${RX3DEV_PORT:-4481}
engine=$RX3DEV/opt/rx3 data=$RX3DEV/data
console=$data/console bridge=$engine/bridge/rx3_web.py pid=$RX3DEV/bridge.pid
all=stems,keyshift,key-sync,key-match,effective-key,beatfx-eq,browse-columns,theme-white,touch-cue,samples,asshole-mode,beatjump-32bars,beatjump-no-quantize,decoder-sleep,search-latin

stop() {
    [ -f "$pid" ] || return 0
    kill "$(cat "$pid")" 2>/dev/null || true
    for _ in $(seq 20); do kill -0 "$(cat "$pid")" 2>/dev/null || break; sleep .5; done
    rm -f "$pid"
}

case ${1:-} in
    stop) stop; exit ;;
    start) ;;
    *) sed -n '3,6s/^# *//p' "$0"; exit 2 ;;
esac
[ -f "$bridge" ] && [ -d "$console" ] || { echo "no emulator in $RX3DEV: see $here/README.md" >&2; exit 1; }
stop
# The test copy starts the player through launch.sh, which loads the modules the way the drive does.
python3 -I - "$bridge" <<'P'
import sys
text = open(sys.argv[1], encoding="utf-8").read()
if "rx3dev-launch" not in text:
    stock = '"-c", f"cd /root/pdj && exec'
    if text.count(stock) != 1:
        sys.exit("this emulator version starts the player in another way: update run.sh")
    text = text.replace(stock, '"-c", f"[ -f /rx3dev-launch.sh ] && exec /usr/bin/env HOME=/root /bin/sh /rx3dev-launch.sh {binary} -a; cd /root/pdj && exec')
    open(sys.argv[1], "w", encoding="utf-8").write(text)
P
python3 -B "$here/stage.py" "$console" "${2:-$all}"
install -m 755 "$here/launch.sh" "$console/rx3dev-launch.sh"
mkdir -p "$data/user/USB1" "$data/user/USB2" "$data/user/Backups"
[ -d "$data/user/USB1/PIONEER" ] || python3 -B "$here/make_drive.py" "$data/user/USB1"
python3 -B "$here/make_samples.py" "$console/root/rx3dev-usb"
export RX3_HOME=$data RX3_PORT=$RX3DEV_PORT
setsid nohup python3 -I "$bridge" --chroot "$console" --log "$data/console.log" --host 127.0.0.1 --port "$RX3DEV_PORT" \
    --rt "$engine/lib/rx3rt.so" --layers "$data/usb" --memory "$data/ports.json" --copies "$data/user/Backups" \
    --usb1 "$data/user/USB1" --usb2 "$data/user/USB2" --tracks "$data/test-tracks" > "$data/bridge.log" 2>&1 < /dev/null &
echo $! > "$pid"
for _ in $(seq 60); do
    sleep 1
    if curl -s "http://127.0.0.1:$RX3DEV_PORT/api/status" | grep -q '"boot": false'; then
        sleep 5; echo "ready: http://127.0.0.1:$RX3DEV_PORT"; exit
    fi
done
echo "the console did not start: see $data/bridge.log and $data/console.log" >&2; exit 1
