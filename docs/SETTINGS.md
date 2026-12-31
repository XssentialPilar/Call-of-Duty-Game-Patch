# Display, controls, sound and language settings

## Choose a resolution

Open **Options → System → Graphics** and choose **Aspect ratio** before opening **Video mode**. Use the double arrow to advance through groups of ten. It cycles back to the first page after the last. Select a row, apply the change and confirm the video restart.

| Setting | Filter | Example |
| --- | --- | --- |
| Automatic | Current Windows desktop proportions at game startup | 1920 × 1200 on a 16:10 desktop |
| 4:3 | Classic format | 1024 × 768 |
| 16:9 | Widescreen | 1920 × 1080 |
| 16:10 | Taller widescreen | 1680 × 1050 |

Automatic uses the desktop dimensions reported by Windows. If the desktop runs at a different ratio from the physical panel, the desktop determines the filter. Restart after changing the primary display.

The list combines Windows display modes with additional proportional sizes for windowed use. Entries are sorted by descending width and deduplicated by width. Near-standard ratios have a tolerance of approximately 0.125%. The first row is the largest matching candidate, while the selected row can be a smaller saved mode. A listed size may be rejected by a fullscreen driver. Try a driver-supported size or windowed mode if that happens.

The list has capacity for 96 entries. The dimension guard permits widths from 640 through 32768, heights from 480 through 32768 and at most 167,772,160 pixels. The mode test exercises 16:10 lists through 16384 × 10240. Actual rendering and screenshot capture also depend on the OpenGL driver, GPU and available 32-bit address space.

## How settings persist

| Client | Configuration file |
| --- | --- |
| Call of Duty single-player | `main/config.cfg` |
| Call of Duty multiplayer | `main/config_mp.cfg` |
| United Offensive single-player | `uo/uoconfig.cfg` |
| United Offensive multiplayer | `uo/uoconfig_mp.cfg` |

Windows can redirect writes for legacy applications installed under protected directories. Confirm that you are inspecting the configuration used by the running client. Each client stores its own choices.

The patch archives `cd_width`, `cd_height`, `cd_aspect` and `cd_full`. The aspect values are 0 for Automatic, 1 for 4:3, 2 for 16:9 and 3 for 16:10. `cd_video_saved` activates the saved texture and fog settings in `cd_opt0` through `cd_opt4`. The renderer uses the custom video mode. Explicit command-line overrides have priority at startup.

If an old setting returns, check shortcut arguments and remove conflicting display overrides from a backed-up copy of your own startup script. Confirm that the game can write its configuration, apply the new mode, exit normally and reopen the same client.

## Gamepad controls

Version 1.7.0 adds **Options → Controls → Gamepad** to all four clients. Choose a controller slot and a layout, then open **Button guide** to see the current assignments. Leave **Button icons** on **Automatic** to follow the active device. Each client saves its own preferences. See the [controller guide](CONTROLLERS.md) for the full settings list and input behavior.

## Campaign controls

In the original game, open **Options → Controls → Move**. Select Run for a held key or Toggle Run to switch running on and off with successive presses. On first initialization, Shift is assigned only if it is free and no hold key is already set. Hover over a binding and press Delete to clear it. Existing aim bindings remain separate.

The campaign uses a 40% increase over the current movement speed. In a Burnville test the speed setting changed from 190 to 266 and returned to 190. United Offensive retains its native movement behavior. The patch does not add running to multiplayer.

## Sound preferences

Open **Options → System → Sound**, choose the provider and sample rate, apply, then exit normally. The patch stores the requested values in `cd_provider` and `cd_rate`. A device may fall back to another backend. Check the active provider before diagnosing a mismatch. The patch cannot add hardware support for EAX.

## Exclusive fullscreen

With fullscreen enabled, the game keeps its native exclusive display mode. Alt+Tab is passed to Windows. The game minimizes on focus loss without activating itself. Automated tests cover the window messages for all four clients. The isolated desktop rejected exclusive mode switching, so switching out and back on a live display remains unverified.

## Interface and movies

Wide scenes retain vertical coverage. Tall scenes retain horizontal coverage. Text and interactive elements stay proportional. The menu uses softened side artwork where the original background cannot fill the screen. Movies keep their source framing. Narrow footage can have black margins. An entirely black picture with audible playback is a separate issue.

Startup uses 32-bit color, disables hardware gamma adjustment and sets overbright bits to zero. When comparing brightness, use the same desktop color settings and scene in both windowed and fullscreen modes.

## Languages

**Options → System → Language** checks for the base language archive `main/localized_<language>_pak0.pk3`. United Offensive also checks for `uo/localized_<language>_pakuo00.pk3`. The checks use the name and minimum file size. A damaged or incomplete installation can still require repair. The selector does not download additional languages.

The new aspect labels follow the active game language. The engine identifiers cover English, British English, French, German, Italian, Spanish, Russian, Polish, Korean, Traditional Chinese, Japanese, Simplified Chinese and Thai. Confirm the language change and allow the game to restart. Font and character support depends on the installed game data.

The installer separately offers Spanish, English, Portuguese, French, German, Italian, Russian, Polish, Turkish, Japanese, Korean and Simplified Chinese. Changing the installer language has no effect on the game's language.

[Gallery](GALLERY.md) · [Installation and recovery](INSTALL.md)
