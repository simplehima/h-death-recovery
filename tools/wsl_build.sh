#!/bin/bash
# usage: wsl_build.sh <windows tree path as /mnt/...>
set -e
SRC="$1"
cd /root/twrp
rm -rf device/samsung/a55x; mkdir -p device/samsung
cp -r "$SRC" device/samsung/a55x
rm -rf device/samsung/a55x/.git device/samsung/a55x/docs
# A Windows checkout writes git symlinks as small text files. Turn the busybox applet links back into symlinks,
# otherwise the build copies them through the toybox symlinks and overwrites toybox itself.
( cd device/samsung/a55x/recovery/root/system/bin
  for f in *; do
    [ -f "$f" ] && [ ! -L "$f" ] && [ "$(stat -c %s "$f")" -le 20 ] || continue
    c=$(tr -d '\0\r\n' < "$f")
    if [ "$c" = busybox ] || [ "$c" = /system/bin/busybox ]; then ln -sf busybox "$f"; fi
  done
  echo "applet links: $(find . -maxdepth 1 -type l -lname busybox | wc -l)" )
O=out/target/product/a55x/recovery/root/system/bin
if [ -f $O/toybox ] && [ "$(stat -c %s $O/toybox)" -lt 1000 ]; then rm -f $O/toybox; echo "removed corrupted toybox from out"; fi
sh device/samsung/a55x/theme/install_theme.sh /root/twrp/bootable/recovery
python3 device/samsung/a55x/tools/twrp-patches/apply_gui_patches.py /root/twrp/bootable/recovery
source build/envsetup.sh >/dev/null
export ALLOW_MISSING_DEPENDENCIES=true
lunch twrp_a55x-eng
mka vendorbootimage -j$(nproc)
echo BUILD_DONE
ls -la out/target/product/a55x/vendor_boot.img
