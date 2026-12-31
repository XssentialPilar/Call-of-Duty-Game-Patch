# Private controller provider

Build from the repository root on Windows with `python -B renderer/devices/build.py`. This needs the project's 32-bit LLVM-MinGW tools and Python dependencies plus CMake and Ninja on PATH. The result is `renderer/Juego/CoDGamepad.dll`. The build never installs files in a game folder.

The first build fetches [SDL 3.4.22](https://github.com/libsdl-org/SDL/releases/tag/release-3.4.22) and [SDL GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB/tree/7593c5fe37f730b9a0dba7f60e1cb2d22ee6e4de). Both downloads are pinned by SHA-256. For offline builds put `SDL3-3.4.22.zip` and `gamecontrollerdb.txt` in the directory selected by `COD1_SDL_CACHE`, which defaults to `%LOCALAPPDATA%\CoD1-Display-Patch\SDL3-3.4.22`. Use a private, trusted cache. SDL links statically, and RCDATA resources 101, 102 and 103 contain the Windows mappings, [SDL license](SDL-LICENSE.txt) and [mapping license](DB-LICENSE.txt).

## Host contract

Call the three C exports with the x86 `__cdecl` convention on the input thread. Check that `CodPadVersion()` returns `0x43445001` before attempting to read a device. Query `CodPadRead(slot, &sample, &page, &instance)` once per port, using [pad::Sample](../../src/pad.hpp).

| Result | Meaning |
| --- | --- |
| 0 | Connected. The model page is 0–16 and the SDL instance ID identifies the connection. |
| 1167 | Slot unavailable. Keep using the SDL provider for other slots. |
| 0xffffffff | Provider initialization failed. The host can fall back to system XInput for all slots. |

If the library cannot load, the host can also use XInput. Run only one provider at a time. A replacement controller can reuse a slot, so release held actions and wait for neutral on an instance change. On shutdown call `CodPadClose()` before unloading the DLL and outside the loader lock.

The build checks the DLL exports, ABI, licenses and absence of an external SDL dependency. It exercises the same input code in a separate test process with four simultaneous virtual controllers, removal, replacement and restart. The 17 classification cases cover the known model pages. A driver can conceal a physical model. Confirm actual USB, Bluetooth and adapter behavior separately.
