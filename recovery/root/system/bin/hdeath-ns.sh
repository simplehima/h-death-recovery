#!/system/bin/sh
# H-Death Recovery: run one TEEgris/KeyMint daemon inside a private mount namespace.
#  - the real vendor partition is bound over /vendor, so the secure OS sees the
#    expected path (it identifies callers by the sha256 of the executable path)
#  - the phone's Android 17 bionic + linker are bound over /system/bin/linker64
#    (the vendor binaries need newer libc symbols than this A12 recovery has)
#  - binder, libbinder and friends stay the recovery's own so they match its servicemanager
B=/system/bin/busybox
H=/system/hdeath
$B mount --bind $H/a17/linker64 /system/bin/linker64
$B mount --bind /tmp/vndr /vendor
export LD_LIBRARY_PATH=$H/a17:$H/v34:/vendor/lib64:/system/lib64
exec "$@"
