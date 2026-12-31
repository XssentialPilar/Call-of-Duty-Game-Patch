# Building the Windows installer

This source tree builds the **1.7.0** installer locally. The build reads a game installation and assembles the patch in an isolated output directory. It leaves the input directory untouched. Use a fresh checkout and a clean game installation for a release build.

The build runs `renderer/window_test.py` against the four linked window procedures. It checks Alt+Tab, ordinary Tab, activation and minimization using simulated Windows calls. For a live check, enable exclusive fullscreen, switch to a second application, switch back and verify that input and resolution recover.

## Requirements

| Component | Purpose |
| --- | --- |
| Modern Windows with a 32-bit application environment | Runs the test clients, PowerShell artwork steps and executable checks |
| Python 3.11 or later | Build orchestration, binary parsing and archive generation |
| `pefile`, `unicorn` and `Pillow` from [requirements.txt](../requirements.txt) | PE resource processing, offline x86 adapter tests and controller icon packaging |
| LLVM-MinGW with `i686-w64-mingw32-clang`, `i686-w64-mingw32-clang++` and `i686-w64-mingw32-windres` on PATH | Builds the 32-bit renderer, controller module, tools and setup executable |
| CMake and Ninja on PATH | Configures and builds the static x86 SDL library |
| Windows PowerShell and PowerShell 7 | Provides `powershell.exe` and `pwsh.exe` for the installer artwork |

The reference build used Python 3.12. The build machine requirements differ from the Windows subsystem targeted by the installer.

### Controller module and artwork

`build.py` runs [renderer/devices/build.py](../renderer/devices/build.py) before building the clients. The first run downloads SDL 3.4.22 and a pinned SDL GameControllerDB revision, then verifies both files against their SHA-256 digests. For offline use, put the matching `SDL3-3.4.22.zip` and `gamecontrollerdb.txt` in `%LOCALAPPDATA%\CoD1-Display-Patch\SDL3-3.4.22` or set `COD1_SDL_CACHE` to a private cache directory. The [module notes](../renderer/devices/README.md) link to both sources and licenses.

The resulting `renderer/Juego/CoDGamepad.dll` in the staging tree links SDL statically. It embeds the 874 Windows mapping entries and both license notices. The installer packages one copy for the four clients. Running `python -B renderer/devices/build.py` separately builds and tests the module in the checkout. The full build creates its own copy in staging.

The repository includes [finished Photoshop exports](../renderer/pad_art/finished/) with 16, 20, 24, 28, 32, 48, 64 and 128 pixel cells. A normal build only needs these PNGs and Pillow for the button artwork. [pad_icons.py](../renderer/pad_icons.py) packs all eight sizes for 17 button profiles into TGA textures for the two interface archives. It derives button combinations from [the input mapper](../src/pad.hpp). The renderer selects a size based on the actual screen height of each icon and aligns the square to pixel edges.

### Required game data

Building the complete package requires all four [recognized executable revisions](INSTALL.md#supported-originals). The build looks for matching hashes in the game directory, then in `backup-og-exe`, then among the older `.cod1-original` copies.

The current asset pipeline uses the **Spanish Deluxe Edition** as its reference. Supply both original game directories with their complete stock archives. In particular, the scripts read the following inputs.

- `main/pak0.pk3`, `main/pak5.pk3`, `main/pak8.pk3` and `main/localized_spanish_pak0.pk3`
- `uo/pakuo03.pk3` and `uo/localized_spanish_pakuo00.pk3`
- The original archives containing the menu definitions and `levelshots/deadscreen/american.jpg`
- `call_of_duty_1.ico` and `united_offensive.ico` with six original 32-bit DIB frames

The list highlights direct dependencies. The menu builder scans additional PK3 files, so keep unrelated mods outside the build input. Renaming a foreign-language archive will not supply missing materials. The resulting installer includes prebuilt interface resources and can detect an individual supported client.

## Build

Run these commands in PowerShell from the repository root. Supply the game folder when prompted. Keep it outside the checkout.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Get-Command i686-w64-mingw32-clang, i686-w64-mingw32-clang++, i686-w64-mingw32-windres, cmake, ninja, powershell.exe, pwsh.exe
$gameRoot = Read-Host 'Game installation directory'
.\.venv\Scripts\python.exe -B build.py "$gameRoot"
if ($LASTEXITCODE -ne 0) { throw 'Build or tests failed' }
```

Use the Python interpreter directly to avoid changing the machine's script execution policy. Keep Python assertions enabled. The build stops when a required process fails.

## Output

- `out/Call_of_Duty_Game_Patch_Setup.exe` is the local 1.7.0 installer.
- `out/Call_of_Duty_Game_Patch_Setup.exe.sha256` is its checksum.
- `out/build-*/` contains disposable build inputs, test binaries, generated headers, patched client executables and interface archives. Keep the entire staging directory private.

A failed build can leave a previous successful installer at the top of `out`. Check the exit status before taking any files. Archive metadata and toolchain timestamps can change the installer checksum between builds. Compare the generated client hashes in `renderer/pruebas.json` inside the staging directory when investigating differences.

## Tests run by the build

1. **Image validation.** The builder checks input hashes, renderer call sites, resource layouts and the final PE checksum.
2. **Renderer emulation.** `renderer/verificar.py` runs the linked 32-bit adapters in Unicorn over 19 viewport sizes. The staging file `renderer/pruebas.json` records the actual count for each client along with its hash and the tested sizes.
3. **Mode enumeration.** `renderer/prueba_modos.cpp` supplies simulated driver modes. It checks descending order, the largest matching entry, ratio tolerance, page wrap and smaller sizes. It never changes the physical display.
4. **Device module.** The module builder checks x86 exports, mapping and license resources and the absence of a separate SDL DLL import. `renderer/devices/test_devices.cpp` checks 17 classification cases and exercises four virtual devices, removal, replacement and restart. The client checks the `CodPadVersion` contract before reading devices.
5. **Controller behavior.** `renderer/test_pad.cpp` exercises input transitions, layout changes and combinations. `renderer/verify_padmenus.py` checks the generated panels across four clients, three layouts and 13 language slots. It also compares all eight packed icon sizes with the source pixels and checks the separate campaign start and multiplayer continue prompts.
6. **Gameplay text.** `renderer/test_prompt_formats.py` checks Spanish token repairs against synthetic cases and the supplied game data. `renderer/pad_tutorial.py` verifies controller phrases, language encodings, and required format arguments during compilation. The controller tests compare native colored notifications and ordinary labels, resolve chords, reject incomplete markers and exercise input changes. Renderer checks also cover rectangular icon submissions and the bounds of the selected texture cell. The [controller guide](CONTROLLERS.md#verification) explains how to audit the original archives separately.
7. **Installation.** `installer/test.py` uses the non-elevated test build in temporary folders. It checks all 15 nonempty subsets of supported clients, byte-preserving restoration, DLL ownership and repair, unknown files, rollback with locked files and modifications after installation. If the input folder contains a recognized earlier controller client, it also tests upgrades with a temporary copy and checks recovery when multiple builds share the same DLL.
8. **Release separation.** The test verifies that the release binary omits the test-only environment entry point. Only the release binary requests elevation.

## Manual release checks

Use a disposable copy for each test. Confirm movie playback on a wide desktop, change video mode and texture quality, quit and reopen the same client. Inspect the menu edges, HUD, language list and pause screen. Compare the restored clients against the stock hashes. Check upgrade behavior separately using a previous release and its genuine recovery records.

The reference run covered all four clients, 16:9 and 16:10 movie playback, an ultrawide multiplayer demo and migration from version 1.2. The full multilingual matrix, physical 8K and 16K rendering, online play and Windows XP runtime behavior remain unverified.

Follow the [physical controller checklist](CONTROLLERS.md#verification) for USB, Bluetooth and adapter tests. The [vibration report](VIBRATION.md) describes the optional offline scan.

[Architecture](ARCHITECTURE.md) · [Project overview](../README.md)
