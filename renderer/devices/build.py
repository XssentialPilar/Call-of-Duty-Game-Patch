"""Build the private 32-bit gamepad provider. Never write to the game directory."""
import hashlib
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from urllib.request import urlopen
from zipfile import ZipFile

import pefile

HERE = Path(__file__).resolve().parent
RENDERER = HERE.parent
OBJ = RENDERER / "obj" / "devices"
DEST = RENDERER / "Juego" / "CoDGamepad.dll"
VERSION = "3.4.22"
SDL = f"SDL3-{VERSION}"
CACHE = Path(os.environ.get("COD1_SDL_CACHE", Path(os.environ["LOCALAPPDATA"]) / "CoD1-Display-Patch" / SDL)).resolve()
SRC = CACHE / SDL
BUILD = CACHE / "i686-llvm-input"
DB_REV = "7593c5fe37f730b9a0dba7f60e1cb2d22ee6e4de"
CC = "i686-w64-mingw32-clang"
CXX = CC + "++"
RC = "i686-w64-mingw32-windres"


def dependency(url, digest):
    path = CACHE / url.rsplit("/", 1)[1]
    if not path.exists():
        print("Fetching", path.name, flush=True)
        with urlopen(url, timeout=120) as response:
            data = response.read(32 * 1024 * 1024)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Download checksum mismatch for {path.name}")
        with tempfile.NamedTemporaryFile(dir=CACHE, delete=False) as file:
            file.write(data)
        os.replace(file.name, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check the cached copy of {path.name}")
    return path


def run(*args):
    subprocess.run(args, cwd=OBJ, check=True)


def library():
    package = dependency(
        f"https://github.com/libsdl-org/SDL/releases/download/release-{VERSION}/{SDL}.zip",
        "a1835e60125cce9a84ebc6f8cc45895b548d6d4303ff6a35567440b21d3d0fe8")
    if not (SRC / "CMakeLists.txt").is_file():
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            with ZipFile(package) as archive:
                archive.extractall(temp)
            (Path(temp) / SDL).rename(SRC)
    # SDL checks for the DirectInput headers only when building audio or video.
    # We compile with that check enabled and initialize only SDL_INIT_GAMEPAD.
    options = {
        "CMAKE_SYSTEM_NAME": "Windows", "CMAKE_SYSTEM_PROCESSOR": "x86",
        "CMAKE_C_COMPILER": Path(shutil.which(CC)).as_posix(),
        "CMAKE_CXX_COMPILER": Path(shutil.which(CXX)).as_posix(),
        "CMAKE_RC_COMPILER": Path(shutil.which(RC)).as_posix(),
        "CMAKE_C_FLAGS": "-ffunction-sections -fdata-sections",
        "CMAKE_BUILD_TYPE": "MinSizeRel",
    }
    for key in "SHARED TEST_LIBRARY TESTS INSTALL EXAMPLES WASAPI DISKAUDIO VIDEO POWER DIALOG TRAY HAPTIC".split():
        options["SDL_" + key] = "OFF"
    for key in "STATIC DIRECTX AUDIO JOYSTICK HIDAPI VIRTUAL_JOYSTICK".split():
        options["SDL_" + key] = "ON"
    configure = ("cmake", "-S", SRC, "-B", BUILD, "-G", "Ninja",
                 *(f"-D{k}={v}" for k, v in options.items()))
    run(*configure)
    # A compiler path change can cause CMake to reset the options on its own
    # automatic second pass. Reapply them before asking Ninja for the target.
    if "SDL_STATIC:BOOL=ON" not in (BUILD / "CMakeCache.txt").read_text(encoding="utf-8"):
        run(*configure)
    run("cmake", "--build", BUILD, "--target", "SDL3-static", "--parallel", "6")
    return BUILD / "libSDL3.a"


def dependencies():
    # Separate staging builds share only SDL. Serialize source extraction and
    # Ninja configuration so a clean checkout can never read a half-built archive.
    with (CACHE / "build.lock").open("a+b") as lock:
        lock.seek(0)
        deadline = time.monotonic() + 600
        while True:
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(.25)
        shutil.copyfile(library(), OBJ / "libSDL3.a")
        resources()


def resources():
    db = dependency(
        f"https://raw.githubusercontent.com/mdqinc/SDL_GameControllerDB/{DB_REV}/gamecontrollerdb.txt",
        "5156e1b381397ae7d06644d28967668fa9efa17fa3764a0d78d9761a6006c61d")
    windows = [line for line in db.read_bytes().splitlines() if b",platform:Windows," in line]
    if not windows:
        raise ValueError("Controller database contains no Windows mappings")
    (OBJ / "windows.txt").write_bytes(b"\n".join(windows) + b"\n")
    for name in ("SDL-LICENSE.txt", "DB-LICENSE.txt"):
        shutil.copyfile(HERE / name, OBJ / name)
    shutil.copyfile(HERE / "notices.rc", OBJ / "notices.rc")
    run(RC, "-i", "notices.rc", "-o", "notices.o")
    print(f"Embedded {len(windows)} Windows controller mappings", flush=True)


def main():
    for name in (CC, CXX, RC, "cmake", "ninja"):
        if not shutil.which(name):
            raise SystemExit(f"Required gamepad build tool missing: {name}")
    CACHE.mkdir(exist_ok=True, parents=True)
    OBJ.mkdir(exist_ok=True, parents=True)
    DEST.parent.mkdir(exist_ok=True, parents=True)
    dependencies()
    def link(src, target, *flags):
        run(CXX, "-std=c++17", "-Os", "-static", "-ffunction-sections", "-fdata-sections",
            "-Wl,--no-insert-timestamp,--gc-sections", "-s", *flags, "-I", SRC / "include",
            HERE / src, "notices.o", "libSDL3.a", "-ldinput8", "-luser32", "-lgdi32", "-lwinmm",
            "-limm32", "-lole32", "-loleaut32", "-lversion", "-luuid", "-ladvapi32",
            "-lsetupapi", "-lshell32", "-o", target)
    dll = OBJ / DEST.name
    link("controller.cpp", dll, "-shared")
    with pefile.PE(str(dll)) as image:
        exports = {e.name for e in image.DIRECTORY_ENTRY_EXPORT.symbols}
        if image.FILE_HEADER.Machine != 0x14c or exports != {b"CodPadVersion", b"CodPadRead", b"CodPadClose"}:
            raise ValueError("Wrong gamepad provider ABI")
        if any(mod.dll.lower() == b"sdl3.dll" for mod in image.DIRECTORY_ENTRY_IMPORT):
            raise ValueError("Unexpected external SDL dependency")
        entries = next(r.directory.entries for r in image.DIRECTORY_ENTRY_RESOURCE.entries if r.id == 10)
        if {r.id for r in entries} != {101, 102, 103}:
            raise ValueError("Missing mappings or license resources")
    link("test_devices.cpp", "test_devices.exe")
    run(OBJ / "test_devices.exe")
    os.replace(dll, DEST)
    print(DEST.name, hashlib.sha256(DEST.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
