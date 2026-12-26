#!/bin/sh
# SPDX-License-Identifier: MPL-2.0
# Runs inside the dev chroot as the player command: loads the modules the way
# autoexec.sh does, patches the dev copy of the player, then starts it.
BIN=$1; shift
CFG=/root/rx3dev-usb; mkdir -p $CFG/RX3_RUNTIME; USB=$CFG
rm -f $CFG/RX3_STEMS; if [ -d /root/rx3dev-stems ]; then ln -s /root/rx3dev-stems $CFG/RX3_STEMS; else ln -s /media/usb1/sda1/RX3_STEMS $CFG/RX3_STEMS; fi
LOG=/tmp/rx3dev-session.txt; : > $LOG
LOGGING=1; PROC_ROOT=/proc; PATCH_TABLE=""; PATCH_OFFSETS=""; SUPPORTED_SHA1=""
PREPARE_HOOKS=""; AFTER_LAUNCH_HOOKS=""; POST_LAUNCH_HOOKS=""; REPORT_HOOKS=""
RBP_PRELOAD=""; RBP_READY_FILES=""; RBP_PID_READY_FILES=""; RBP_DIAGNOSTIC_FILES=""
RUNTIME_PRELOAD_ENTRIES=""; PREVIOUS_PRELOAD=""; NEED_RBP_RESTART=0; RESTART_REQUESTED_BY=""
RUNNING_HOOK=""; LOADED_MODULES=""; DISABLED_MODULES=""; INACTIVE_MODULES=""
CURRENT_MODULE=""; CURRENT_NAMESPACE=""; MODULE_LOAD_FAILED=0; PID=""
[ -s /proc/meminfo ] || printf "MemTotal: 1026000 kB\nMemFree: 812000 kB\nMemAvailable: 900000 kB\n" > /proc/meminfo
OUT=$USB/RX3_RUNTIME; TMP=/tmp/rx3-runtime; RBP=/root/pdj/$BIN
say() { echo "$@" >> $LOG; }
. /mnt/iso/lib/module-api.sh
while IFS= read -r m; do
    CURRENT_MODULE=""; f=/mnt/iso/modules/$m/module.sh
    if [ -e "$f" ]; then . "$f"; else module_begin "$m" "$(printf %s "$m" | tr - _)"; fi
done < /mnt/iso/modules/index
say "loaded:$LOADED_MODULES failed=$MODULE_LOAD_FAILED"
rm -rf $TMP; mkdir -p $TMP
[ -f /root/pdj/$BIN.dev-stock ] || cp -L /root/pdj/$BIN /root/pdj/$BIN.dev-stock
[ -f /root/pdj/rbp.orig ] || cp /root/pdj/rbp /root/pdj/rbp.orig
cp /root/pdj/$BIN.dev-stock /root/pdj/$BIN.dev; chmod 755 /root/pdj/$BIN.dev
extract_guarded_words $TMP
i=0
printf '%s\n' "$PATCH_TABLE" | while read -r OFF S P LABEL; do
    [ -n "$OFF" ] || continue; i=$((i+1))
    dd if=/root/pdj/$BIN.dev bs=1 skip=$OFF count=4 2>/dev/null | cmp -s - $TMP/stock$i || { say "MISMATCH $OFF $LABEL"; continue; }
    dd if=$TMP/patched$i of=/root/pdj/$BIN.dev bs=1 seek=$OFF conv=notrunc 2>/dev/null
    say "patched $OFF $LABEL"
done
activate_modules; export_settings
run_hooks "$PREPARE_HOOKS" || say "PREPARE FAILED"
reconcile_module_set
commit_runtime_stage || say "COMMIT FAILED"
discard_runtime_stage
say "preload=$RBP_PRELOAD disabled=$DISABLED_MODULES inactive=$INACTIVE_MODULES"
cd /root/pdj
mv -f $BIN.dev rbp   # the core only starts inside /root/pdj/rbp
rm -f $BIN; ln -s rbp $BIN   # shims know the player as rbp-pi (argv[0]), the core as /root/pdj/rbp
[ -e /root/rx3dev-probe ] && export RX3_RENDER_PROBE=1
export LD_PRELOAD=/lib/rx3shim.so${RBP_PRELOAD:+:$RBP_PRELOAD}
exec ./$BIN "$@"
