# Using OTA on the ported ROM

This page explains how to make the ROM's **Settings → Software update** check for updates, download them, and install them, optionally through H-Death Recovery.

**Risk:** flashing can hardbrick a phone. We are not responsible for any hardbrick, data loss or other damage. See the full disclaimer in [BYH4 to BYI4 OTA](BYH4-to-BYI4-OTA.md).

Status labels used below: **Verified** means tested on the phone. **Reference** means the steps follow the documented LineageOS and AOSP behaviour but have not been run on this ROM. **Untested** means it may not work as written.

## Two update paths

| Path | Used for | Recovery needed |
|---|---|---|
| A. A/B virtual update (update_engine) | Full ROM updates | No. The phone installs in the background and reboots once. |
| B. Recovery zip | Recovery updates, or ROMs without a payload | Yes. The ROM stages the zip and reboots to recovery. |

Prefer path A for ROM updates. Path B is what H-Death Recovery supports for itself.

## 1. Make the ROM talk to the OTA server

The server is the A55X OTA platform (`https://ota.vps.ibrahim-azab.com`). The ROM side needs the LineageOS Updater app, or any Updater that reads the same JSON.

1. Include the Lineage `Updater` app in the ROM and give it the server URL through a resource overlay:

   ```xml
   <string name="updater_server_url" translatable="false">https://ota.vps.ibrahim-azab.com/api/v1/updates/{device}/{type}</string>
   ```

2. Set these build properties so `{device}` and `{type}` resolve. The device name must match what you publish under:

   ```
   ro.lineage.device=a55x
   ro.lineage.releasetype=stable
   ro.build.display.id=<unique string for every release>
   ```

   The Updater compares the build timestamp and the display id, so each release needs a new one.

3. Sign the ROM and every update with the same key. The Updater refuses an update signed with a different key.

4. Keep the Updater app from being killed in the background. Mark it as a privileged system app and add it to the battery optimisation allow list.

Status: **Reference**.

## 2. Make "Software update" in Settings open the Updater

Samsung's Settings opens `com.wssyncmldm` (Samsung's own update client) for this entry. On a ported ROM that app has nothing to talk to. Pick one:

- **Hide it and add a shortcut.** Disable `com.wssyncmldm` in the ROM (`pm disable-user` in a first-boot script, or remove it from the image). Add a launcher shortcut to `org.lineageos.updater/.UpdatesActivity`.
- **Redirect the entry.** Patch the Settings APK (smali) so the "Software update" preference starts the Updater activity instead of `wssyncmldm`. This makes the Settings entry itself work.

Status: **Untested**. Redirecting needs a Settings smali patch for the specific ROM base. Ask the ROM developer to do it.

## 3. Path A: update without recovery

If the update zip contains `payload.bin` and `payload_properties.txt`, the Updater hands them to `update_engine`. The phone writes the inactive slot while Android runs, then reboots into it. No recovery step is involved. When the phone uses virtual A/B, the first boot finishes the merge on its own.

The server item must carry what the Updater needs: download URL, size, and sha256 (`id`). The platform already returns these.

Status: **Reference**.

## 4. Path B: reboot to recovery and flash automatically

This path is for recovery zips, including H-Death Recovery's own updates.

### What works (Verified)

The ROM downloads the zip and writes two files to `/sdcard/H-Death/ota/` (see [docs/OTA.md](../OTA.md) for the `update.json` format):

```
update.zip
update.json
```

Then it reboots to recovery:

```java
PowerManager pm = (PowerManager) context.getSystemService(Context.POWER_SERVICE);
pm.reboot("recovery");
```

H-Death Recovery sees `update.json` at start, skips the intro, and opens the **Updates** page with the staged version. The user taps **Verify** then **Flash**. Recovery refuses to flash if the size or sha256 does not match.

### What does not work yet (Untested)

Fully automatic flashing, with no tap, would use an OpenRecoveryScript file:

```
install /sdcard/H-Death/ota/update.zip
reboot
```

written to `/cache/recovery/openrecoveryscript`. In our test the phone rebooted to recovery, landed on the Updates page, and left the script unread. TWRP only runs the script when `/data` is unlocked, and on this phone `/data` is encrypted and decryption happens after the GUI starts. Until that timing is fixed, treat automatic flashing as unsupported and use the tap flow above.

Do not rely on the `--update_package` value in the stock bootloader control block. TWRP ignores it.

## 5. Publishing an update

1. Build the recovery flashable zip:

   ```
   python tools/make-ota-zip.py vendor_boot.img 2.4 out.zip
   ```

2. Publish it to the platform under the `a55x-recovery` device:

   ```
   API_TOKEN=<token> PUBLISH_LINK=/path/to/publish-link.sh tools/publish-recovery.sh out.zip https://host/out.zip 2.4 hdeath-2.4 stable "changelog"
   ```

   The script wraps the platform's `publish-link.sh` (in the `a55x-ota-platform` repo) with `DEVICE=a55x-recovery`. For a ROM zip, run `publish-link.sh` directly with the ROM device name. The zip must already be hosted at the direct URL you pass.

3. Check the result: `curl https://ota.vps.ibrahim-azab.com/api/v1/updates/a55x-recovery/stable`.

Keep the ingest token in your shell environment or a secrets store. Never commit it.

## 6. Security

- The ROM Updater downloads over HTTPS with normal certificate checks.
- Recovery's own downloader (`wget` in BusyBox) does not verify TLS certificates. Integrity there relies only on the sha256 and size in `update.json`. Prefer staging from the ROM, and do not fetch in recovery over untrusted networks.
- The flashable zip also verifies its own image hash and reads each partition back after writing.

## 7. Troubleshooting

| Symptom | Check |
|---|---|
| Updater shows no updates | Open the item URL in a browser. Check `ro.lineage.device`, `releasetype` and that the build id is newer. |
| Update downloads but will not install | The signing key differs from the installed ROM. |
| Phone reboots to recovery but the Updates row is missing | `update.json` is not in `/sdcard/H-Death/ota/`, or `/data` is still locked. Unlock first. |
| Verify says "bad hash" | The file changed after the server computed `id`. Download again. |
| Flash succeeds but the old recovery stays | The phone booted the other slot. Reboot to recovery again and check the active slot on the home screen. |
| `failed to mount /sec_efs` | Harmless on this build. The TEE init already mounts it at `/efs`. |
| Stuck in the console | Tap **Close** at the bottom, tap the title bar, or press back. |

Support: https://t.me/GalaxyA55Global

Stock firmware update (BYH4 to BYI4): [BYH4 to BYI4 OTA](BYH4-to-BYI4-OTA.md)
