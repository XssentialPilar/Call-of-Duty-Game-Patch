<p align="center"><img src="docs/images/icon.png" width="152" alt="Game Patch icon"></p>

# Call of Duty Game Patch

Play **Call of Duty (2003) 1.5** and **United Offensive 1.51** on Windows at your desktop resolution. The patch keeps menus and the HUD in proportion, remembers your settings and adds optional gamepad controls to campaign and multiplayer.

**[Download 1.7.0 for Windows](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/download/v1.7.0/Call_of_Duty_Game_Patch_Setup.exe)** · [SHA-256](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/download/v1.7.0/Call_of_Duty_Game_Patch_Setup.exe.sha256) · [Release notes](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/tag/v1.7.0) · [Screenshot gallery](docs/GALLERY.md)

## What the patch includes

| Feature | In the game |
| --- | --- |
| Widescreen and ultrawide | See more of the scene horizontally on wide displays while keeping the original vertical view. Menus, the compass and the status panels retain their proportions. |
| Video and movies | Match the desktop automatically or choose 4:3, 16:9 or 16:10. Browse resolutions from largest to smallest. Movies keep their original framing. |
| Keyboard and gamepad | Keep existing bindings or play with a controller. The original campaign also offers separate keys for holding or toggling Run. |
| Sound and preferences | Each client remembers its applied video settings, requested sound provider, sample rate and controller preferences. |
| Languages and shortcuts | Setup offers 12 languages. The game lists installed language packs. Separate SP and MP icons identify the four clients. |
| Installation and recovery | Keep your usual shortcuts. Setup checks the executables, saves verified originals and can restore them from the same installer. |

## New in 1.7.0

Open **Options → Controls → Gamepad** to choose **Default**, **Tactical** or **Left-handed**. The button guide shows the actions available in your current game and mode. In the default layout, use the shoulder buttons to cycle through weapons and grenades. Tap X on Xbox or Square on PlayStation to reload. Hold the same button to interact or swap weapons.

Supported hints can switch between keyboard labels and controller icons while they are on screen. Automatic detection selects the artwork, and you can choose from **17 icon profiles** if an adapter reports a different model. If a remapper keeps bringing back keyboard labels, choose **Always show icons**.

[See the new training prompts](docs/images/training-ps3.jpg) · [Controller guide and button layouts](docs/CONTROLLERS.md) · [Display, sound and keyboard settings](docs/SETTINGS.md)

## Install or upgrade

1. Close the game. Download the [installer](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/download/v1.7.0/Call_of_Duty_Game_Patch_Setup.exe) and [checksum](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/download/v1.7.0/Call_of_Duty_Game_Patch_Setup.exe.sha256) to the same folder. [Verify the download](docs/INSTALL.md#before-installation).
2. Run **Call_of_Duty_Game_Patch_Setup.exe**. Select the game folder containing the executables. A `+` marks each client eligible for installation or upgrade.
3. Choose **Install Patch** and launch the game from its usual shortcut. Under **Options → System → Graphics**, choose **Aspect ratio**, then **Video mode**. Apply and confirm the restart.

Keep `backup-og-exe` and the recovery records beside the installed archives. To undo the patch, close the game, reopen the installer and choose **Restore originals**. See [installation and recovery](docs/INSTALL.md) for repairs and upgrades.

## Compatibility

Setup recognizes specific Windows x86 builds of `CoDSP.exe`, `CoDMP.exe`, `CoDUOSP.exe` and `CoDUOMP.exe`. You can install the patch with any supported subset and its required game data. Check the [original file hashes](docs/INSTALL.md#supported-originals) if setup shows `[?]`.

Each client uses one active controller at a time. This release does not include split-screen play or [vibration](docs/VIBRATION.md). Device recognition depends on Windows, the driver and any adapter in use. Exclusive fullscreen focus changes have been tested in simulation. Live Alt+Tab behavior still needs confirmation.

[Build and tests](docs/BUILD.md) · [Architecture and recovery files](docs/ARCHITECTURE.md) · [Version history](CHANGELOG.md)

This independent community project requires a separately installed copy of the game. Game names, artwork and original assets belong to their respective owners. The repository excludes game executables, original game archives, profiles and saved games.
