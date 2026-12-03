<p align="center"><img src="docs/logo/hdeath-splash.gif" alt="H-Death Recovery boot animation" width="360"></p>

# H-Death Recovery

TWRP 12.1 based recovery for the **Samsung Galaxy A55 5G (SM-A556E, `a55x`)**, made for the DeathUI 9 port ROM (Android 17 system on the A55 Android 14 vendor, firmware BYI4).

Made by **Hima** ([@Hima_Simple](https://t.me/Hima_Simple)) and **Death** ([@Death_s2](https://t.me/Death_s2)).
Support group: https://t.me/GalaxyA55Global

## Status

| Feature | State |
|---|---|
| Boots, touch, USB/adb, MTP | Working (v1) |
| Crypto / FBE code built in (`keystore2`, `Decrypt_*`) | Working (v1) |
| Data decrypt with PIN (TEEGRIS keymint and gatekeeper) | **In progress.** `/data` does not mount yet on v1 |
| Branded splash and credits | Working |
| Modern UI theme | In progress |
| In-recovery OTA updater | Planned |

v1 is a test build. Do not rely on it for backups of encrypted `/data` until decrypt is finished.

## Why not plain TWRP

The Lyinceer tree for this device lacked `TW_INCLUDE_CRYPTO` and `TW_INCLUDE_CRYPTO_FBE`, so the recovery had no decryption at all. This tree turns them on (with metadata decrypt) and adds the TEEGRIS init chain, following the working Samsung M35 recipe. The userdata partition uses `aes-256-xts` file encryption with `wrappedkey_v0` metadata encryption, so the key must be unwrapped by the TEE.

## Build

Needs a TWRP 12.1 minimal manifest checkout (about 35 GB, 60 to 90 minutes first sync).

```bash
repo init -u https://github.com/minimal-manifest-twrp/platform_manifest_twrp_aosp.git -b twrp-12.1 --depth=1
repo sync -c -j4 --no-tags --no-clone-bundle
git clone https://github.com/simplehima/h-death-recovery.git -b main device/samsung/a55x
source build/envsetup.sh
export ALLOW_MISSING_DEPENDENCIES=true
lunch twrp_a55x-eng
mka vendorbootimage
```

Or run the **build** workflow under the Actions tab (`workflow_dispatch`). It uploads the `hdeath-recovery` artifact.

The output `vendor_boot.img` replaces only the recovery ramdisk. It must be repacked into the stock `vendor_boot` of your kernel (page size 2048, header v4, AVB footer kept) and flashed as an Odin `.tar`. Keep a backup of your current `vendor_boot` so you can go back.

## Flash

Download mode, Odin, put the tar in the **AP** slot. Back up first. You flash at your own risk.

## Credits

- TWRP team and the minimal-manifest-twrp project
- [Lyinceer](https://github.com/Lyinceer) for the original `a55x` device tree this is based on
- The Galaxy M35 TWRP tree authors for the TEEGRIS decrypt recipe
- OrangeFox Recovery for UI and feature inspiration

## License

Same as the upstream trees: Apache-2.0 for the device tree files, GPL where upstream binaries (BusyBox) require it.
