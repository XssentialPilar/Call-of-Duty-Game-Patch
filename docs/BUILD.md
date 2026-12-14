# Building the Windows installer

The build reads a local game installation and assembles a new installer in an isolated output directory. It does not install the patch into the input directory. Use a fresh checkout and a clean game installation for a release build.

The build runs `renderer/window_test.py` against the four linked window procedures. It checks Alt+Tab, ordinary Tab, activation and minimization using simulated Windows calls. For a live check, enable exclusive fullscreen, switch to a second application, switch back and verify that input and resolution recover.

## Requirements

| Component | Purpose |
| --- | --- |
| Modern Windows with a 32-bit application environment | Runs the test clients, PowerShell artwork steps and executable checks |
| Python 3.11 or later | Build orchestration, binary parsing and archive generation |
| `pefile` and `unicorn` | PE resource processing and offline x86 adapter tests |
| LLVM-MinGW with `i686-w64-mingw32-clang++` and `i686-w64-mingw32-windres` on PATH | Builds the 32-bit renderer, tools and setup executable |
| Windows PowerShell and PowerShell 7 | Provides `powershell.exe` and `pwsh.exe` for the installer artwork |

The reference build used Python 3.12. The build machine requirements differ from the Windows subsystem targeted by the installer.

### Required game data

Building the complete package requires all four [recognized executable revisions](INSTALL.md#supported-originals). The build looks for matching hashes in the game directory, then in `backup-og-exe`, then among the older `.cod1-original` copies.

The current asset pipeline uses the **Spanish Deluxe Edition** as its reference. Supply both original game directories with their complete stock archives. In particular, the scripts read the following inputs.

- `main/pak0.pk3`, `main/pak5.pk3`, `main/pak8.pk3` and `main/localized_spanish_pak0.pk3`
- `uo/pakuo03.pk3` and `uo/localized_spanish_pakuo00.pk3`
- The original archives containing the menu definitions and `levelshots/deadscreen/american.jpg`
- `call_of_duty_1.ico` and `united_offensive.ico` with six original 32-bit DIB frames

The list highlights direct dependencies. The menu builder scans additional PK3 files, so keep unrelated mods outside the build input. Renaming a foreign-language archive will not supply missing materials. The downloadable installer uses prebuilt interface resources and can detect an individual supported client.

## Build

Run these commands in PowerShell from the repository root. Supply the game folder when prompted. Keep it outside the checkout.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Get-Command i686-w64-mingw32-clang++, i686-w64-mingw32-windres, powershell.exe, pwsh.exe
$gameRoot = Read-Host 'Game installation directory'
.\.venv\Scripts\python.exe -B build.py "$gameRoot"
if ($LASTEXITCODE -ne 0) { throw 'Build or tests failed' }
```

Use the Python interpreter directly to avoid changing the machine's script execution policy. Keep Python assertions enabled. The build stops when a required process fails.

## Output

- `out/Call_of_Duty_Game_Patch_Setup.exe` is the release installer.
- `out/Call_of_Duty_Game_Patch_Setup.exe.sha256` is its checksum.
- `out/build-*/` contains disposable build inputs, test binaries, generated headers, patched client executables and interface archives. Keep the entire staging directory private.

A failed build can leave a previous successful installer at the top of `out`. Check the exit status before taking any files. Archive metadata and toolchain timestamps can change the installer checksum between builds. Compare the generated client hashes in `renderer/pruebas.json` inside the staging directory when investigating differences.

## Tests run by the build

1. **Image validation.** The builder checks input hashes, renderer call sites, resource layouts and the final PE checksum.
2. **Renderer emulation.** `renderer/verificar.py` runs the linked 32-bit adapters in Unicorn over 19 viewport sizes. The reference build completed 1,634 checks per client, 6,536 in total.
3. **Mode enumeration.** `renderer/prueba_modos.cpp` supplies simulated driver modes. It checks descending order, the largest matching entry, ratio tolerance, page wrap and smaller sizes. It never changes the physical display.
4. **Installation.** `installer/test.py` uses the non-elevated test build in temporary folders. It checks all 15 nonempty subsets of supported clients, byte-preserving restoration, unknown files, locked files and modifications after installation.
5. **Release separation.** The test verifies that the release binary omits the test-only environment entry point. Only the release binary requests elevation.

## Manual release checks

Use a disposable copy for each test. Confirm movie playback on a wide desktop, change video mode and texture quality, quit and reopen the same client. Inspect the menu edges, HUD, language list and pause screen. Compare the restored clients against the stock hashes. Check upgrade behavior separately using a previous release and its genuine recovery records.

The reference run covered all four clients, 16:9 and 16:10 movie playback, an ultrawide multiplayer demo and migration from version 1.2. The full multilingual matrix, physical 8K and 16K rendering, online play and Windows XP runtime behavior remain unverified.

[Architecture](ARCHITECTURE.md) · [Project overview](../README.md)
