# Installation and recovery

## Supported originals

The stock files below are the inputs used to build version 1.6.0. A modified executable can display the same product version and still differ internally. The installer checks SHA-256 values before choosing a patch.

| Executable | Required original SHA-256 |
| --- | --- |
| CoDMP.exe | 2b9f5825f8fe1173d6831a7ef4f967e813a6bf620343e7428c8ffae712cdeae9 |
| CoDSP.exe | c755c7da411c87039ade462a2299402c3c4ca5c4fc4f1ae5cea6e25b05c69f47 |
| CoDUOMP.exe | 64a5aab259160324078fb5f13f835d26128ba2c3c19d104a493f228434d9d205 |
| CoDUOSP.exe | c17e57c060f08ef65d7cddea738cced61ab7ccb6d98df95fe185b1ab8aa7e325 |

The base game requires the `main` directory. United Offensive requires `uo` and its normal base-game dependencies. The installer accepts a subset of the four supported clients. The source build needs all four.

## Before installation

1. Close all game clients. Keep a separate copy of saved games, configuration files and third-party modifications.
2. Download the installer and its `.sha256` companion from the [same release](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/tag/v1.6.0).
3. In PowerShell, open the download folder and run the following check on a system with `Get-FileHash`.

```powershell
$expected = (Get-Content -LiteralPath .\Call_of_Duty_Game_Patch_Setup.exe.sha256 -Raw).Split(' ')[0]
$actual = (Get-FileHash -LiteralPath .\Call_of_Duty_Game_Patch_Setup.exe -Algorithm SHA256).Hash
if ($expected -ne $actual) { throw 'Installer checksum mismatch' }
```

The checksum checks file integrity against the published value. The installer is unsigned.

## Install or upgrade

Run the installer and approve elevation if Windows asks. Select the directory containing the executable files, one level above `main` and `uo`. The installer checks its own location and common installation directories. Use **Browse** if necessary.

| Indicator | Meaning |
| --- | --- |
| `+` | A supported original or known previous patch can be installed or upgraded. |
| `[OK]` | This build is already present. Restore is available for recognized patched files. |
| `[?]` | The file is readable but its hash is unknown. It is skipped. |
| `–` | The executable or required directory is missing or inaccessible. |

Select **Install Patch** and confirm the destination. Keep using the normal shortcuts. The patch replaces recognized executables under their existing names. Shortcuts that specifically point to a retired `Display - …` launcher need to be redirected to the normal game executable.

Upgrades from recognized 1.1 through 1.5 patch builds require the corresponding verified originals. During migration, old `.exe.cod1-original` files move into `backup-og-exe`. Only recognized legacy launchers are eligible for removal. Keep older backups in place until the upgrade succeeds.

## What changes on disk

| Relative location | Purpose |
| --- | --- |
| `CoD*.exe` | Recognized clients receive the display adapter and icon resources. |
| `backup-og-exe/` | Original executables, with their original filenames. |
| `main/zzzz_display.pk3` | Base-game interface materials and menus. |
| `uo/zzzz_display.pk3` | Expansion materials, menus and required shared UI resources. |
| `zzzz_display.pk3.cod1-original` beside each installed archive | Recovery record containing checksums and any previous archive data. Keep this file even when it is small. |

The game writes display preferences to its own configuration when settings are applied. The installer does not package or transfer player profiles.

## Restore

1. Close the game. Return to the installer used for this installation.
2. Select the same directory. Confirm the patched entries show `[OK]`.
3. Choose **Restore originals**. Verified executables are restored, and the previous UI archive is restored or the patch archive is removed if none existed.
4. Relaunch the game. Display preferences stored by the client may remain in its configuration.

## Troubleshooting

- **No eligible files.** Check the folder level and compare the original file hashes with the table. Avoid mixing files from different game revisions.
- **Upgrade refuses to proceed.** Check for a missing or modified backup, a conflicting file in `backup-og-exe` or a previously edited UI archive. Preserve those files before investigating.
- **A file is locked.** Close all clients and any tool that is editing the folder. Retry after the lock is released.
- **Interrupted installation.** Preserve any `.cod1-hold`, `.cod1-new` and backup files. An unexpected process exit can interrupt rollback. Compare file hashes before moving anything. A clean game repair and a separate backup are the safest recovery path when provenance is uncertain.
- **Changes disappear on restart.** See [settings and precedence](SETTINGS.md). Check launch options, configuration write access and conflicting mods.

When reporting an issue, include the game version, affected executable, its hash, resolution, aspect selection and exact steps. Remove personal directories, account names and unrelated desktop content from screenshots and logs.

[Project overview](../README.md)
