# H-Death Recovery OTA

Recovery updates reuse the A55X OTA platform (`simplehima/a55x-ota-platform`). Recovery builds are published under their own device name, `a55x-recovery`, so they never mix with ROM builds.

The recovery side is finished. The only missing piece is the ROM-side integration, described in "What the ROM Updater must do" below.

## How an update reaches the phone

There are two paths. Both end in the same place: a verified `update.zip` plus `update.json` in `/sdcard/H-Death/ota/`.

1. **ROM Updater (recommended).** The ROM's Updater app already talks to the platform over HTTPS with normal certificate checks. It downloads the recovery zip, writes the metadata, and reboots to recovery.
2. **In recovery.** If the phone has internet (for example USB tethering), or the zip was copied by hand, the Updates screen can fetch and verify it itself.

In recovery, open **Updates** on the Flash tab. Buttons: **Check** (asks the server for the newest release), **Download**, **Verify** (sha256 and size), **Flash** (runs the zip through the normal install flow).

## Staging contract

Files in `/data/media/0/H-Death/ota/` (the same folder is `/sdcard/H-Death/ota/` once data is decrypted):

| File | Content |
|---|---|
| `update.zip` | Recovery flashable zip built with `tools/make-ota-zip.py` |
| `update.json` | Metadata, one flat object (below) |

```json
{
  "id": "<sha256 of update.zip, lowercase hex>",
  "version": "2.4",
  "build_id": "hdeath-2.4",
  "size": 12345678,
  "url": "https://dl.example.com/H-Death_Recovery_v2.4.zip",
  "filename": "H-Death_Recovery_v2.4.zip",
  "changelog": "What changed"
}
```

These field names match each item in `response[]` returned by `GET /api/v1/updates/a55x-recovery/<channel>`, so the Updater can write the platform item as is.

Recovery refuses to flash if the file size or sha256 does not match `update.json`. The flashable zip also carries its own image hash and verifies each partition after writing.

## What the ROM Updater must do (system integration)

1. Query `GET <platform>/api/v1/updates/a55x-recovery/stable` and pick the newest item.
2. Compare its `version` with the installed recovery version. The recovery's own version is the `VERSION=` line in `/system/etc/hdeath-ota.conf` and is shown on the recovery home screen. Suggested ROM-side source: a system property such as `ro.hdeath.recovery.version` set by the ROM build.
3. Download `url` over HTTPS and check size and sha256 (`id`).
4. Write `update.zip` and `update.json` to `/sdcard/H-Death/ota/`.
5. Reboot to recovery (`PowerManager.reboot("recovery")`). The Updates row shows the staged version.
6. Optional: after the next boot, delete the staged files when the installed version matches.

Nothing here needs the ROM to be running during the update, so it still works if the ROM does not boot.

## Configuring the recovery client

Edit `recovery/root/system/etc/hdeath-ota.conf` before building:

```
VERSION=2.4
OTA_URL=https://your-platform-domain
DEVICE=a55x-recovery
CHANNEL=stable
```

`OTA_URL` ships as `https://ota.example.com`. The client refuses to run until it is replaced.

## Security note

The recovery ships BusyBox `wget`, whose TLS layer does not verify server certificates. An in-recovery download is therefore protected only by the sha256 and size in `update.json`. When `update.json` comes from the ROM Updater (verified HTTPS) that is trustworthy. When the recovery fetches the metadata itself, treat it as a convenience, not a security boundary. Prefer the ROM Updater path.

## Publishing a release

1. Build the recovery and repack it into the stock `vendor_boot` (see the README).
2. Make the flashable zip:
   ```
   python tools/make-ota-zip.py vendor_boot.img 2.4 H-Death_Recovery_v2.4.zip
   ```
3. Host the zip (R2, GitHub Releases, any direct link).
4. Register it with the platform:
   ```
   API_TOKEN=... PUBLISH_LINK=/path/to/publish-link.sh \
     tools/publish-recovery.sh H-Death_Recovery_v2.4.zip https://dl.example.com/H-Death_Recovery_v2.4.zip 2.4 hdeath-2.4 stable "Changelog"
   ```
   `publish-link.sh` lives in `integration/scripts/` of the platform repo. The wrapper sets the device to `a55x-recovery`; the script computes size and sha256 and posts the release.

Note: `publish-link.sh` in the platform repo has the site URL baked in (`__PUBLIC_URL__` is replaced when downloaded from the platform's Integrate page). Download your copy from there.

## Client commands

`/system/bin/hdeath-ota` accepts `status`, `check`, `fetch`, `verify`, `clean`. The Updates screen calls these, and you can run them from the recovery terminal.
