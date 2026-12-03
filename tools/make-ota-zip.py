#!/usr/bin/env python3
"""Build a flashable H-Death Recovery update zip.

Usage: make-ota-zip.py vendor_boot.img VERSION out.zip

The zip holds the new vendor_boot.img, its sha256, and a shell update-binary
that writes it to both vendor_boot slots after verifying the hash.
TWRP runs it with the standard (updater API, fd, zip) arguments.
"""
import hashlib, sys, zipfile

SCRIPT = r'''#!/sbin/sh
# H-Death Recovery self-update. TWRP passes: $1=api $2=fd $3=zip
OUT=/proc/self/fd/$2
ZIP="$3"
# recovery has no applet links: build them from busybox so dd, unzip, sha256sum, ... resolve
BB=$(command -v busybox || echo /system/bin/busybox)
"$BB" mkdir -p /tmp/hdbb && "$BB" --install -s /tmp/hdbb 2>/dev/null
PATH=/tmp/hdbb:$PATH
ui() { echo "ui_print $1" > "$OUT"; echo "ui_print" > "$OUT"; }
T=/tmp/hd_update
rm -rf "$T"; mkdir -p "$T"
unzip -o "$ZIP" vendor_boot.img vendor_boot.sha256 -d "$T" >/dev/null 2>&1 || { ui "unzip failed"; exit 1; }
WANT=$(cat "$T/vendor_boot.sha256")
GOT=$(sha256sum "$T/vendor_boot.img" | cut -d' ' -f1)
[ -n "$GOT" ] && [ "$WANT" = "$GOT" ] || { ui "Image hash mismatch, aborting"; exit 1; }
N=$(wc -c < "$T/vendor_boot.img")
ui "H-Death Recovery @VERSION@"
for S in a b; do
  DEV=/dev/block/by-name/vendor_boot_$S
  [ -e "$DEV" ] || continue
  ui "Writing vendor_boot_$S"
  dd if="$T/vendor_boot.img" of="$DEV" bs=1M 2>/dev/null || { ui "Write to $DEV failed"; exit 1; }
  sync
  CHK=$(head -c "$N" "$DEV" | sha256sum | cut -d' ' -f1)
  [ -n "$CHK" ] && [ "$CHK" = "$WANT" ] || { ui "Verify of $DEV failed"; exit 1; }
done
rm -rf "$T"
ui "Done. Reboot to recovery to load the new version."
exit 0
'''

def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    img, version, out = sys.argv[1:]
    data = open(img, 'rb').read()
    sha = hashlib.sha256(data).hexdigest()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('META-INF/com/google/android/update-binary', SCRIPT.replace('@VERSION@', version))
        z.writestr('META-INF/com/google/android/updater-script', '# intentionally empty\n')
        z.writestr('vendor_boot.img', data)
        z.writestr('vendor_boot.sha256', sha + '\n')
    print(f'{out}\nsha256 of image: {sha}')

main()
