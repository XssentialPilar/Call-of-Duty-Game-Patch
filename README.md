<p align="center"><img src="docs/images/icon.png" width="152" alt="Game Patch icon"></p>

# Call of Duty Game Patch

Play **Call of Duty (2003) 1.5** and **United Offensive 1.51** on Windows at your desktop resolution. The patch keeps menus and the HUD in proportion, remembers your settings and adds optional gamepad controls to campaign and multiplayer.

**[Download 1.7.0 for Windows](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/download/v1.7.0/Call_of_Duty_Game_Patch_Setup.exe)** · [SHA-256](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/download/v1.7.0/Call_of_Duty_Game_Patch_Setup.exe.sha256) · [Release notes](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/tag/v1.7.0) · [Screenshot gallery](docs/GALLERY.md)

[![The squad at Brécourt Manor in a 64:27 ultrawide view, with the compass, health and ammunition visible](docs/images/brecourt-ultrawide.jpg)](https://raw.githubusercontent.com/XssentialPilar/Call-of-Duty-Game-Patch/main/docs/images/brecourt-ultrawide.jpg)

*Brécourt Manor · Ultrawide · [Unedited screenshot at 16,384 × 6,912](https://raw.githubusercontent.com/XssentialPilar/Call-of-Duty-Game-Patch/main/docs/images/brecourt-ultrawide.jpg) (26.8 MiB)*

## What the patch includes

Open any preview for the full, uncropped screenshot.

<table>
<tr>
<td width="50%" valign="top">
<a href="docs/images/bastogne-wide.jpg"><img width="100%" src="docs/images/features/widescreen.jpg" alt="Bastogne at 1920 × 810 with the full compass and status panel visible"></a>
<br>Wide displays show more of the scene on both sides. The vertical view stays intact, and the menus and HUD keep their proportions.
</td>
<td width="50%" valign="top">
<a href="docs/images/british-intro.jpg"><img width="100%" src="docs/images/features/movies.jpg" alt="Video playback with the original framing of the British campaign film"></a>
<br>Match your desktop or choose 4:3, 16:9 or 16:10. Resolutions appear from largest to smallest. Movies keep their original framing.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/images/training-ps3.jpg"><img width="100%" src="docs/images/features/controls.jpg" alt="Keyboard and gamepad support with DualShock 3 prompts in training"></a>
<br>Keep your keyboard bindings or use a controller with live button prompts. In the original campaign, hold a key to run or toggle running on and off.
</td>
<td width="50%" valign="top">
<a href="docs/images/sound.jpg"><img width="100%" src="docs/images/features/sound.jpg" alt="Sound settings showing 44 kHz and the selected audio provider"></a>
<br>Each client remembers your video and controller settings, preferred sound provider and sample rate.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/images/brecourt-es.jpg"><img width="100%" src="docs/images/features/languages.jpg" alt="Brécourt mission title in Spanish alongside the four SP and MP icons"></a>
<br>Setup offers 12 languages. The game lists installed language packs. SP and MP badges distinguish campaign from multiplayer in both games.
</td>
<td width="50%" valign="top">
<a href="docs/images/setup.png"><img width="100%" src="docs/images/features/recovery.jpg" alt="Setup showing four eligible clients and the option to restore originals"></a>
<br>Setup checks the game files and backs up verified originals. Keep using your shortcuts and reopen the installer to restore the original files.
</td>
</tr>
</table>

## New in 1.7.0

Open **Options → Controls → Gamepad** to choose **Default**, **Tactical** or **Left-handed**. The button guide shows the actions available in your current game and mode. In the default layout, use the shoulder buttons to cycle through weapons and grenades. Tap X on Xbox or Square on PlayStation to reload. Hold the same button to interact or swap weapons.

Supported hints can switch between keyboard labels and controller icons while they are on screen. Automatic detection selects the artwork, and you can choose from **17 icon profiles** if an adapter reports a different model. If a remapper keeps bringing back keyboard labels, choose **Always show icons**.

[Campaign running](docs/SETTINGS.md#campaign-controls) · [Controller guide and button layouts](docs/CONTROLLERS.md) · [Display, sound and keyboard settings](docs/SETTINGS.md)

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
