# Manual OTA: BYH4 to BYI4

This page explains how to move a Galaxy A55 (SM-A556E) from stock firmware **A556EXXSABYH4** to **A556EXXSABYI4** with Samsung's own OTA, so both A/B slots end up with matching bootloader firmware before DeathUI Seamless OTA updates are used.

The steps come from the DeathUI developer's guide. We checked the OTA file (see "What the OTA contains") but we have not run these steps ourselves.

## Disclaimer

**You do this at your own risk.** Flashing firmware, bootloaders and recoveries can permanently brick a phone (a hardbrick), erase your data, trip Knox, and void your warranty. The authors of H-Death Recovery, the DeathUI developers and everyone who contributed are **not responsible for any hardbrick, bootloop, data loss, damaged hardware or any other harm** that results from following this page or using any file linked from it. Read every step first. If you do not understand a step, stop and ask in the support group before you continue.

## Who this is for

Only phones that are on **unmodified stock BYH4**. Do not install this incremental OTA on DeathUI or on any other modified firmware. The update checks the exact contents of `system`, `vendor`, `product`, `odm` and other partitions, and it fails on anything that is not stock BYH4. A partial or failed attempt on modified firmware can leave the phone in a state that is hard to recover.

## Requirements

- Galaxy A55 (SM-A556E)
- Stock firmware A556EXXSABYH4
- Bootloader binary A (10)
- At least 60% battery
- A full backup of everything you care about

## Files

1. **Samsung BYH4 to BYI4 OTA** (a `.bin` file): https://github.com/DeathThoughts/deathui-v7-audit/releases/download/BYI4-OTA/622f5a517ede477bad718ad39febbed6.bin
2. **Shizuku**: https://github.com/RikkaApps/Shizuku/releases
3. **SystemUI Tuner**: https://play.google.com/store/apps/details?id=com.zacharee1.systemuituner

Put the OTA `.bin` file in the root of the internal storage.

## Steps

### 1. Set up Shizuku

1. Turn on Developer options.
2. Turn on Wireless debugging.
3. Open Shizuku, then pair and start the Shizuku service.
4. Give SystemUI Tuner access to Shizuku.

### 2. Open Samsung's hidden OTA installer

1. Open SystemUI Tuner.
2. Go to Lock Screen Shortcuts.
3. Pick the left or right shortcut.
4. Choose Software Update.
5. Select this activity: `com.wssyncmldm/com.idm.fotaagent.enabler.ui.admin.main.AdminMainActivity`
6. Lock the phone.
7. Open the new shortcut from the lock screen.

### 3. Install the OTA

1. Choose **Sideload**.
2. Pick the `.bin` file you downloaded.
3. Let the update finish. Do not interrupt it.
4. Reboot when the updater asks.

If verification fails, stop. Do not retry in a loop and do not flash anything else. Write down the exact error and ask for help.

### 4. Check the result

After the reboot, open Settings, About phone, Software information. The build must read **A556EXXSABYI4**. Send a screenshot of that page to the developer and say whether the install finished without errors.

### 5. After that

- **Do not switch slots by hand.** Both slots' bootloaders must be verified before Seamless OTA is tested. A bootloader in the inactive slot that does not match can cause a permanent hardbrick.
- To go back to DeathUI and H-Death Recovery, follow the DeathUI install guide and flash the recovery again. The OTA replaces `boot`, `init_boot` and `vendor_boot` in full, so any recovery you had is gone.
- Do not flash older firmware over BYI4. The OTA includes a newer bootloader, and older bootloaders are likely to be refused because of rollback protection.

## What the OTA contains

We read the payload header and manifest. This is a summary, not a guarantee.

- Type: incremental A/B, BYH4 to BYI4, device `a55x`, Android 15, security patch 2025-09-01.
- Updated with deltas, which need stock BYH4 as the source: `system`, `vendor`, `product`, `odm`, `system_dlkm`, `vendor_dlkm`, `prism`.
- Replaced in full: `boot`, `init_boot`, `vendor_boot`, `dtbo`, `vbmeta`, `vbmeta_system`, `bootloader`, `radio`, `tzsw`, `tzar`, `ldfw`, `keystorage`, `uh`, `up_param`, `optics`, `cp_debug`, `fld`, `harx`, `drm_plugin` and `sld`.
- The update writes to the inactive slot, so both slots' firmware ends up matching once it has run and the phone has booted.

## Why a phone on DeathUI cannot use it

Virtual A/B phones keep no system in the inactive slot. Copying partitions by hand between slots is unsafe for the bootloader and TrustZone partitions and is not supported here. The correct paths are the stock route above, or a full update payload for the ROM itself delivered by the ROM's updater (see [OTA on the ported ROM](OTA-on-the-ported-ROM.md)).

Support: https://t.me/GalaxyA55Global
