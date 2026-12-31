# How the game patch works

## Source map

| Component | Responsibility |
| --- | --- |
| `src/aspect.hpp` | Uniform menu transforms and horizontal or vertical viewport expansion |
| `src/hud.hpp` | Placement of HUD groups relative to screen edges |
| `src/pad.hpp` and `src/pad_prompt.hpp` | Input mapping, tap and hold timing, layout selection and button markers |
| `renderer/devices/` | Shared x86 controller module with static SDL and Windows controller mappings |
| `renderer/pad_native.hpp` and `renderer/pad_inline.hpp` | Client input callbacks, localization, prompt measurement and rendering |
| `renderer/padmenus.py`, `pad_end.py` and `pad_icons.py` | Gamepad settings, button guides, campaign prompts and packed icons |
| `renderer/pad_strings.py` and `renderer/pad_tutorial.py` | Localized button instructions in each supported game encoding |
| `renderer/display.cpp` | Scene, image, text, gradient and movie rendering adapters |
| `renderer/video.hpp` | Display enumeration, saved options and language archive detection |
| `renderer/ediciones.py` | Supported executable fingerprints and per-build renderer layouts |
| `renderer/compilar.py` and `renderer/recursos.py` | Build-specific adapter linking and executable icon resources |
| `renderer/capas.py`, `fondos.cpp` and `letras.cpp` | Menu layers, vignette, glyph textures and HUD definitions |
| `renderer/menus12.py` | Native graphics, resolution and language menus |
| `installer/package.py` | Executable differences, PK3 resources and installer compilation |
| `installer/setup.cpp` | Detection, translation selection, verified updates and recovery |
| `installer/legacy.h` | Previous patch and launcher fingerprints |
| `renderer/run.hpp` and `renderer/run_keys.hpp` | Base campaign speed state, input binding and labels |
| `renderer/preferences.hpp` | Audio preference validation and configuration writes |
| `installer/ModeBadge.cs` and `installer/ModeIcons.ps1` | Six icon sizes per client with mode-specific lettering |
| `installer/CampaignBadge.cs` and `installer/icono.ps1` | Installer badge and icon sizes |

## Viewport geometry

The menu canvas is 640 × 480. For a viewport of width `W` and height `H`, use a uniform scale `s = min(W / 640, H / 480)`. The canvas origin is `((W − 640s) / 2, (H − 480s) / 2)`. UI art, glyphs and pointer positions must agree on this transform. The game already converts some coordinates to physical pixels, so the adapter applies a compensating factor on the expanded axis.

The full-screen scene adapter works in half-angle tangents. Let `x` be the original horizontal half-angle tangent and `y = 0.75x`. A wider display keeps `y` and uses `x′ = y × W / H`. A narrower display keeps `x` and uses `y′ = x × H / W`. The caller's original field-of-view values are restored after submission. Small embedded scene windows follow their original projection.

### HUD and menu layers

The HUD builder adds virtual offsets to the parent groups for the compass and status panels. The renderer recognizes those offsets, removes them and applies a 4% edge inset with compensation for the padding in the original artwork. Child items retain their positions relative to the group.

The main menu has separate background, vignette and foreground layers. Only the decorative background uses a cover transform. Foreground artwork fits inside the original canvas. Solid fades can cover the full viewport. Masks use their opaque outer samples to fill the uncovered region. The outer reflection effect limits its tile count and adjusts the number of fade strips to the available space.

### Cinematics

The original widescreen clear could reach the display after a decoded video frame. The adapter checks both the known clear call site and the cinematic client state. During that draw it confines the clear to the uncovered horizontal margins. The movie submission uses the fitted rectangle and adds top and bottom margins on tall displays. Ordinary gameplay clears and other raw image submissions retain their normal behavior.

## Video state

The graphics menu edits temporary variables. `cd_open` copies saved values into that working set. `cd_changed` rebuilds the list for the selected ratio. `cd_list` resolves a row, and `cd_next` advances the page. `cd_apply` stores the chosen dimensions, ratio, presentation mode and texture settings before the renderer restarts.

On startup the adapter reads the desktop mode, rebuilds the candidate list and selects a valid entry. It sets the custom video variables and replays saved options. The memory budget scales with the larger of the desktop and selected pixel counts. Its automatic contribution is capped at 768 MiB. Explicit startup arguments run afterward. See [display settings](SETTINGS.md) for configuration names.

## Gamepad input and prompts

Each patched client looks for [CoDGamepad.dll](../renderer/devices/README.md) beside its own executable. The module exposes up to four device slots. One active device supplies input at a time. If the module fails to load or initialize, the client tries system XInput. An empty slot leaves the current provider in place.

The renderer resolves action markers into button images using the active layout and icon profile. Text measurement and drawing share the same icon sequence. The game still supplies font metrics, shadows and fading. See [controller settings](CONTROLLERS.md) for layout and device selection.

## Package and recovery model

The builder compares each recognized original with the corresponding locally generated client. Each difference record contains a byte offset, a length and replacement bytes. The installer starts with a verified original, applies the records within the expected output size and checks the resulting SHA-256 digest. Its resources also include the two interface packages, the shared controller DLL and installer artwork.

The installer stages new files alongside their targets and checks them before publication. Originals move into `backup-og-exe`. A prior patch upgrade first checks the existing original against its expected digest. A conflicting destination blocks the migration.

Each interface recovery record contains an existence byte, the installed archive digest, the original archive digest and any original data. This distinguishes a missing original archive from one that happened to be empty. During restoration the current file must still match the installed digest.

The controller module has a separate ownership record in `backup-og-exe/CoDGamepad.dll.state`. It records the SHA-256 digest of an ownership byte followed by the expected DLL hash. Restore keeps a matching preexisting DLL and removes a matching installer-owned copy after restoring the clients. A mixed installation must upgrade earlier controller clients before removing shared files.

The commit loop tracks moves and publications in memory. If a file operation fails, the installer walks the completed jobs in reverse order. This supports rollback for handled failures. It cannot guarantee recovery after power loss or forced termination. Preserve leftover staging files and consult [recovery guidance](INSTALL.md#troubleshooting).

## Distribution boundary

Source builds require local game files. The repository excludes full client binaries, stock archives, generated difference records, private working copies, profiles and logs. The build writes the installer and its checksum separately. The installer contains derived interface resources and executable changes for the recognized versions.

[Build and validation](BUILD.md) · [Project overview](../README.md)
