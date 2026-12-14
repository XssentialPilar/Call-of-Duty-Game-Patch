<p align="center"><img src="docs/images/icon.png" width="152" alt="Game Patch icon"></p>

# Call of Duty Game Patch

A Windows community patch for **Call of Duty (2003) 1.5** and **United Offensive 1.51**. Play at your desktop resolution, keep the original proportions of menus and text, and move the HUD closer to the screen edges on wide displays.

**[Download v1.6.0](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/tag/v1.6.0)** · [Installation and recovery](docs/INSTALL.md) · [Screenshot gallery](docs/GALLERY.md) · [Build from source](docs/BUILD.md)

![United Offensive campaign with the compass and status display aligned to the lower corners](docs/images/campaign.jpg)

## What changes

| Area | Behavior |
| --- | --- |
| Movement | Hold or toggle running in the original campaign. Assign keys under **Options → Controls → Move**. |
| Sound | Retains the requested sound provider and sample rate across restarts. |
| Fullscreen | Keeps exclusive mode and releases focus on task switches. Live Alt+Tab verification is pending. |
| Game icons | SP and MP badges distinguish each client. United Offensive has two stars. |
| Gameplay | Full-screen scenes retain the original vertical field of view on wide displays. Narrower displays retain horizontal coverage. |
| Interface | Uniform scaling preserves text and artwork. The compass and status panels use a relative safe area. |
| Video settings | Choose Automatic, 4:3, 16:9 or 16:10. The largest matching mode comes first. The game remembers applied settings per client. |
| Movies | The widescreen background clear leaves the movie frame visible. Original framing is preserved. |
| Languages | The installer has 12 languages. The game selector checks for locally installed language archives. |
| Installation | Original executable names stay in place. Verified originals are stored under `backup-og-exe`. |

## Quick start

1. Close the game and download `Call_of_Duty_Game_Patch_Setup.exe` from the release. The GitHub source archives are for developers.
2. Run the installer and select the folder containing the game executables. Check the detection line. A `+` marks a supported installation or upgrade.
3. Choose **Install Patch** and confirm the folder. Launch the game through its usual shortcut.
4. In **Options → System → Graphics**, select **Aspect ratio**, then **Video mode**. Apply the change and confirm the video restart.

To undo the installation, run the same installer again and select **Restore originals**. Keep the backup folder and the archive backup records together with the game.

| Installer | In-game settings |
| --- | --- |
| [![Installer with four supported executables](docs/images/setup.png)](docs/images/setup.png) | [![Graphics menu showing Automatic and 1920 × 1200](docs/images/graphics.jpg)](docs/images/graphics.jpg) |

## Compatibility

The installer recognizes specific Windows x86 builds of `CoDSP.exe`, `CoDMP.exe`, `CoDUOSP.exe` and `CoDUOMP.exe`. One supported executable and its game data directory are sufficient for detection. The [compatibility table](docs/INSTALL.md#supported-originals) lists the exact original hashes. Storefront and version labels alone cannot establish compatibility.

The display changes cover all four clients. The new running controls apply only to the original CoDSP campaign. It does not add split-screen multiplayer. Online server compatibility has not been tested. The installer targets Windows XP as its minimum subsystem version. Runtime testing took place on a modern Windows system. High-resolution enumeration through 16K was tested with simulated modes.

## Documentation

- [Installation, upgrade and troubleshooting](docs/INSTALL.md)
- [Display settings, language selection and persistence](docs/SETTINGS.md)
- [Screenshots and visual checks](docs/GALLERY.md)
- [Build requirements and test procedure](docs/BUILD.md)
- [Renderer, package format and rollback](docs/ARCHITECTURE.md)
- [Release notes](CHANGELOG.md)

This is an independent community project. A separately installed copy of the game is required. Game names, artwork and other original assets belong to their respective owners. This repository contains patch source and documentation. Game executables, original game archives, personal profiles and saved games are excluded.
