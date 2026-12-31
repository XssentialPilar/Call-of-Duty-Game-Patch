"""Read-only controller feedback inventory for a complete CoD + UO installation."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import re
import sys
from zipfile import BadZipFile, ZipFile

import pefile
from ediciones import builds


LIMIT = 32 * 1024 * 1024
TEXT = {".cfg", ".gsc", ".menu", ".str", ".shock", ".csv", ".script", ".txt", ".h"}
INPUT = (b"joyGetNumDevs", b"joyGetPosEx", b"joyGetDevCapsA", b"XInputGetState",
         b"SDL_GetGamepadButton", b"SDL_GetGamepadAxis")
OUTPUT = (b"XInputSetState", b"SDL_RumbleGamepad", b"SDL_RumbleJoystick",
          b"SDL_HapticRumblePlay", b"SDL_RunHapticEffect", b"SDL_GameControllerRumble")
OTHER = (b"DirectInputCreate", b"DirectInput8Create", b"SendForceFeedbackCommand",
         b"HidD_SetOutputReport")
FEEDBACK = re.compile(rb"vibrat|haptic|force[ _-]?feedback|(?:play|stop|set|gpad_?)rumble|xinputsetstate", re.I)
CAMERA = re.compile(rb"shellshock|earthquake|screenshake|camerashake|viewshake", re.I)


def api_names(data):
    """Check regular and delay imports, plus explicit names used for runtime lookup."""
    names = set()
    with pefile.PE(data=data, fast_load=True) as image:
        directories = ("DIRECTORY_ENTRY_IMPORT", "DIRECTORY_ENTRY_DELAY_IMPORT")
        image.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_" + d] for d in directories])
        for table in directories:
            for module in getattr(image, table, ()):
                for entry in module.imports:
                    if entry.name:
                        names.add(entry.name)
                    elif module.dll.lower().startswith(b"xinput"):
                        # The XInput ABI also permits ordinal imports.
                        names.add({2: b"XInputGetState", 3: b"XInputSetState"}.get(entry.ordinal, b""))
    for name in INPUT + OUTPUT + OTHER:
        if name in data or name.decode("ascii").encode("utf-16le") in data:
            names.add(name)
    return names


def inspect_image(label, data, counts):
    names = api_names(data)
    for key, group in (("input", INPUT), ("output candidate", OUTPUT), ("review", OTHER)):
        matches = [n.decode("ascii") for n in group if n in names]
        if matches:
            counts[key] += 1
            print(label, key, ", ".join(matches))


def inspect_text(label, data, counts):
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        data = data.decode("utf-16").encode()
    if FEEDBACK.search(data):
        counts["feedback term"] += 1
        print(label, "feedback term, review context")
    if b"rumble" in data.lower():
        counts["rumble references"] += 1
        print(label, "rumble term, review context")
    if CAMERA.search(data):
        counts["camera/effect references"] += 1


def read_file(path):
    if path.stat().st_size > LIMIT:
        raise ValueError(f"File exceeds size limit: {path.name}")
    return path.read_bytes()


def audit(root, candidates):
    counts = Counter()
    for name, (expected, *_) in builds.items():
        installed = read_file(root / name)
        backup = root / "backup-og-exe" / name
        original = read_file(backup) if backup.is_file() else installed
        if hashlib.sha256(original).hexdigest() != expected:
            raise ValueError(f"Missing or unrecognized original: {name}")
        print(name, "SHA-256 verified", "backup" if backup.is_file() else "installed", expected)
        inspect_image("original/" + name, original, counts)
        if installed != original:
            inspect_image("installed/" + name, installed, counts)
    for path in candidates:
        inspect_image("candidate/" + path.name, read_file(path), counts)
    for directory in (root, root / "main", root / "uo"):
        for dll in sorted(directory.glob("*.dll")):
            counts["loose DLLs"] += 1
            inspect_image(str(dll.relative_to(root)), read_file(dll), counts)
        if directory == root:
            continue
        archives = sorted(directory.glob("*.pk3"))
        if not archives:
            raise ValueError(f"No PK3 files in {directory.name}")
        for cfg in sorted(directory.glob("*.cfg")):
            counts["loose configs"] += 1
            inspect_text(str(cfg.relative_to(root)), read_file(cfg), counts)
        for path in archives:
            counts["PK3s"] += 1
            with ZipFile(path) as archive:
                for entry in archive.infolist():
                    key = entry.filename.replace("\\", "/").lower()
                    ext = Path(key).suffix
                    if entry.is_dir() or (ext not in TEXT | {".dll"} and not key.startswith("weapons/")):
                        continue
                    label = f"{directory.name}/{path.name}/{key}"
                    if entry.file_size > LIMIT:
                        raise ValueError(f"Archive entry exceeds size limit: {label}")
                    data = archive.read(entry)
                    if ext == ".dll":
                        counts["packed DLLs"] += 1
                        inspect_image(label, data, counts)
                    else:
                        counts["packed text and weapon entries"] += 1
                        inspect_text(label, data, counts)
    for key in ("output candidate", "feedback term", "review"):
        counts.setdefault(key, 0)
    for key in sorted(counts):
        print(key, counts[key])
    return 1 if counts["output candidate"] or counts["feedback term"] or counts["review"] else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--candidate", type=Path, action="append", default=[],
                        help="also inspect a newly built EXE or DLL (repeatable)")
    args = parser.parse_args()
    try:
        sys.exit(audit(args.game, args.candidate))
    except (OSError, BadZipFile, pefile.PEFormatError, ValueError, RuntimeError) as error:
        parser.exit(2, f"Incomplete scan: {error}\n")
