#!/system/bin/sh
# H-Death Recovery: bring up TEEgris + KeyMint + Gatekeeper so TWRP can decrypt /data.
B=/system/bin/busybox
# getprop/setprop are symlinks to toolbox, and toolbox is only a link to busybox, which has no getprop applet:
# they print the busybox usage text. resetprop is a real binary, so use it for every read and write.
RP=/system/bin/resetprop
gp() { $RP "$1" 2>/dev/null; }
sp() { $RP "$1" "$2" >/dev/null 2>&1; }
LOG=/tmp/hdeath-tee.log
exec >>$LOG 2>&1
echo "== hdeath-tee start $($B date)"
# git on Windows drops exec bits: the bound linker must be executable
$B chmod 755 /system/hdeath/a17/linker64 /system/bin/hdeath-ns.sh
SLOT=$(gp ro.boot.slot_suffix)
[ -z "$SLOT" ] && SLOT=_a
i=0
while [ ! -e /dev/block/mapper/vendor$SLOT ] && [ $i -lt 60 ]; do $B sleep 1; i=$((i+1)); done
if [ ! -e /dev/block/mapper/vendor$SLOT ]; then echo "no vendor$SLOT mapper"; sp crypto.ready 1; exit 0; fi
$B mkdir -p /tmp/vndr /dev/socket/iwt/ca /data/vendor/tee
$B mount -o ro /dev/block/mapper/vendor$SLOT /tmp/vndr || { echo "vendor mount failed"; sp crypto.ready 1; exit 0; }
$B chmod 770 /dev/socket/iwt /dev/socket/iwt/ca
# KeyMint keys are bound to the real ROM's OS version and patch levels: copy them from the phone
$B mkdir -p /tmp/sysr
if $B mount -o ro /dev/block/mapper/system$SLOT /tmp/sysr; then
  P=/tmp/sysr/system/build.prop
  REL=$($B grep -m1 '^ro.build.version.release=' $P | $B cut -d= -f2)
  SPL=$($B grep -m1 '^ro.build.version.security_patch=' $P | $B cut -d= -f2)
  [ -n "$REL" ] && /system/bin/resetprop ro.build.version.release "$REL"
  [ -n "$SPL" ] && /system/bin/resetprop ro.build.version.security_patch "$SPL"
  echo "os=$REL spl=$SPL"
  $B umount /tmp/sysr
fi
VPL=$($B grep -m1 '^ro.vendor.build.security_patch=' /tmp/vndr/build.prop | $B cut -d= -f2)
[ -n "$VPL" ] && /system/bin/resetprop ro.vendor.build.security_patch "$VPL"
echo "vendor spl=$VPL"
run() { n=$1; shift; $B setsid $B unshare -m $B sh /system/bin/hdeath-ns.sh "$@" >/tmp/hdeath-$n.log 2>&1 & }
waitprop() { j=0; while [ "$(gp $1)" != "$2" ] && [ $j -lt 40 ]; do $B sleep 0.5; j=$((j+1)); done; echo "$1=$(gp $1)"; }
run tzdaemon /vendor/bin/tzdaemon
waitprop vendor.tzdaemon Ready
sp vendor.TEEGRIS.loaded true
[ -e /proc/iccc_ready ] && echo 1 > /proc/iccc_ready
run tzts /vendor/bin/tzts_daemon
waitprop vendor.tzts_daemon Ready
run keymint /vendor/bin/hw/android.hardware.security.keymint-service
run gatekeeper /vendor/bin/hw/android.hardware.gatekeeper-service
$B mkdir -p /tmp/hgk
sp ctl.start hdeath_hermes
$B sleep 3
sp ctl.start hdeath_weaver
$B sleep 2
sp ctl.restart keystore2
sp crypto.ready 1
echo "== hdeath-tee done"
# init kills a service's process group when it exits, so stay alive to keep the daemons running
while :; do $B sleep 3600; done
