<p align="center"><img src="docs/logo/banner.png" alt="H-Death Recovery for Galaxy A55" width="100%"></p>

<p align="center"><img src="docs/logo/hdeath-splash.gif" alt="H-Death Recovery boot animation" width="220"></p>

# H-Death Recovery

TWRP 12.1 based recovery for the **Samsung Galaxy A55 5G (SM-A556E, `a55x`)**, made for the DeathUI 9 port ROM (Android 17 system on the A55 Android 14 vendor, firmware BYI4).

Made by **Hima** ([@Hima_Simple](https://t.me/Hima_Simple)) and **Death** ([@Death_s2](https://t.me/Death_s2)).
Support group: https://t.me/GalaxyA55Global

## Screenshots

Taken on a Galaxy A55 running v2.5, with the recovery's own screenshot key (Power + Volume Down).

<p align="center">
<img src="docs/screenshots/device/01-home.png" width="24%"> <img src="docs/screenshots/device/02-flash.png" width="24%"> <img src="docs/screenshots/device/03-backup.png" width="24%"> <img src="docs/screenshots/device/04-tools.png" width="24%">
</p>
<p align="center">
<img src="docs/screenshots/device/05-reboot.png" width="24%"> <img src="docs/screenshots/device/06-install-zip.png" width="24%"> <img src="docs/screenshots/device/07-wipe.png" width="24%"> <img src="docs/screenshots/device/08-confirm-reboot.png" width="24%">
</p>

Home (partition map), Flash, Backup, Tools, Reboot, the zip picker, Factory reset with the red swipe, and a reboot confirm. Mock-ups of the install progress and result pages are in [docs/screenshots/pages_sheet.png](docs/screenshots/pages_sheet.png).

## Download

Get the files from the [latest release](https://github.com/simplehima/h-death-recovery/releases/latest):

| File | Use |
|---|---|
| `H-Death_Recovery_v2.5_odin.tar` | Odin: put it in the **AP** slot (Auto Reboot off), flash, then boot straight into recovery with Power + Volume Up |
| `H-Death_Recovery_v2.5_installer.zip` | Flash from an already installed TWRP or H-Death Recovery. It checks the image hash, writes both vendor_boot slots and reads them back |
| `H-Death_Recovery_v2.5_vendor_boot.img` | Raw image for `fastboot flash vendor_boot` or `dd` |
| `SHA256SUMS.txt` | Hashes of the three files |

An unlocked bootloader is required. Back up first.

## Disclaimer

Flashing recoveries, firmware and bootloaders can permanently brick a phone, erase data, trip Knox and void the warranty. You use everything in this repository at your own risk. The authors and contributors of H-Death Recovery and DeathUI are not responsible for any hardbrick, bootloop, data loss, damaged hardware or other harm. Back up first and read every step before you start.

## Status

| Feature | State |
|---|---|
| Boots, touch, USB/adb, MTP | Working |
| Crypto / FBE code built in (`keystore2`, `Decrypt_*`) | Working |
| Data decrypt through TEEGRIS (keymint, gatekeeper, Weaver bridge) | Working, checked on v2.5 |
| Branded animated splash and credits | Working |
| Partition map UI (`portrait_hdeath` theme) | Working, checked on the phone in v2.5 |
| In-recovery OTA client and Updates screen | Done, see [docs/OTA.md](docs/OTA.md) |
| Shell tools in recovery (`ls`, `getprop`, `reboot`, busybox applets) | Fixed in v2.5. Earlier builds had a broken `toybox` |
| ROM-side Updater integration (stages the update, reboots to recovery) | Open, owned by the ROM developer |

Back up before using any build. Decrypt depends on your device keeping its TEE state intact.

## UI

The theme is called `portrait_hdeath`. It is a partition map: the home tab lists partitions with their live state (locked, mounted, protected), tapping one shows its actions, and the slot A/B switch sits at the top. Home, Flash, Backup, Tools and Reboot tabs sit in a bottom bar, with an Install button always in reach. The Updates row on the Flash tab appears only when the ROM updater has staged an update. The Reboot tab has four tiles, each asking for a swipe to confirm. The Tools tab adds copy log, fix contexts, screenshot and reload theme. Install, Wipe, Backup and Restore share the same cards, round list frames and a swipe slider with a filled track. Zip installs show a progress ring with a live percentage, and a green check or red cross when they finish. The boot logo is a 48 frame animation.

The theme files live in `theme/` and install into a TWRP tree with `theme/install_theme.sh`. `BoardConfig.mk` sets `TW_THEME := portrait_hdeath`. The generators (layout, icons, splash, banner) are in `docs/ui-tools/`. Run `build_map.py` to regenerate the theme XML and previews.

## OTA

Recovery builds are published on the A55X OTA platform under the device name `a55x-recovery`. The Updates screen checks, downloads, verifies and flashes. The flashable zip comes from `tools/make-ota-zip.py` and is registered with `tools/publish-recovery.sh`. Full contract: [docs/OTA.md](docs/OTA.md). Setting up the ported ROM so Settings checks for updates: [OTA on the ported ROM](docs/wiki/OTA-on-the-ported-ROM.md). Moving stock firmware from BYH4 to BYI4: [BYH4 to BYI4 OTA](docs/wiki/BYH4-to-BYI4-OTA.md).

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

Clone on Linux, or on Windows with `git config core.symlinks true`. The busybox applets in `recovery/root/system/bin` are symlinks. If they are checked out as small text files, the build copies them through the `toybox` links and overwrites `toybox`, and every shell command in recovery breaks.

Or run the **build** workflow under the Actions tab (`workflow_dispatch`). It uploads the `hdeath-recovery` artifact.

The output `vendor_boot.img` replaces only the recovery ramdisk. It must be repacked into the stock `vendor_boot` of your kernel (page size 2048, header v4, AVB footer kept) and flashed as an Odin `.tar`. Keep a backup of your current `vendor_boot` so you can go back.

## Flash

Download mode, Odin, put the tar in the **AP** slot. Back up first. You flash at your own risk.

After the first flash, later versions can be installed from inside the recovery through the Updates screen.

## Credits

- TWRP team and the minimal-manifest-twrp project
- [Lyinceer](https://github.com/Lyinceer) for the original `a55x` device tree this is based on
- The Galaxy M35 TWRP tree authors for the TEEGRIS decrypt recipe
- OrangeFox Recovery for UI and feature inspiration

## License

Same as the upstream trees: Apache-2.0 for the device tree files, GPL where upstream binaries (BusyBox) require it.
