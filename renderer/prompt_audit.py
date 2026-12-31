"""Audit stock controller prompts and action names without launching either game.

Run python -B renderer/prompt_audit.py GAME [--json PATH|-] [--strict].
Counts describe candidate resources, not proof that a specific prompt is rendered.
MP and SP share some cgame strings. UO inherits base resources, so the report
keeps shared candidates separate from campaign-specific and multiplayer keys.
No game text, profile bindings or binary data are exported.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from zipfile import BadZipFile, ZipFile

# Some instructions in the shipping resources have no printf or command token.
# Include them by identifier, not by searching translated prose for "press".
STATIC = {
    "EXE_KEYWAIT", "EXE_KEYCHANGE", "MENU_CLICK_TO_START_THE_MISSION",
    "MPMENU_CLICK_TO_CONTINUE", "SCRIPT_FIRE_TO_SKIP", "GMI_SCRIPT_FIRE_TO_SKIP",
    "GMI_SICILY1_GET_ON_BIKE", "GMI_MP_TANK_ACTIVATE_HELP",
    "GMI_BASTOGNE1_PICKUP_HINT", "GMI_BASTOGNE1_DEPLOY_HINT",
    "MPSCRIPT_PRESS_ATTACK_TO_SKIP", "MPSCRIPT_PRESS_USE_TO_SKIP",
    "MPSCRIPT_PRESS_ATTACK_TO_RESPAWN", "MPSCRIPT_PRESS_USE_TO_RESPAWN",
}
COMMAND = re.compile(r"\[\{([+\w .-]+)\}\]")
FORMAT = re.compile(r"%%|%(?:\d+\$)?[0-9.+-]*[sdifu]")
FIELD = re.compile(r'^\s*(REFERENCE|LANG_\w+)\s+(.+?)\s*$', re.I)
COMMENTS = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*.*?\*/', re.S)
BIND = re.compile(r'\bgetkeybinding\s*\(\s*(?:"([+\w .-]+)"|[^)]*)\)', re.I)
ITEM = re.compile(r'\bitemdef\s*\{(.*?)(?=\bitemdef\s*\{|\Z)', re.I | re.S)


def load_files(folder):
    """Use the same archive order as menus12.py. Never extract a PK3 to disk."""
    selected = {}
    for path in sorted(folder.glob("*.pk3"), key=lambda p: p.name.lower()):
        with ZipFile(path) as archive:
            for entry in archive.infolist():
                key = entry.filename.lower().replace("\\", "/")
                if not (key.startswith("localizedstrings/") and key.endswith(".str")
                        or key.startswith("maps/") and key.endswith(".gsc")
                        or key.startswith(("ui/", "ui_mp/")) and key.endswith(("/menus.txt", ".menu"))
                        or key in {"default.cfg", "default_mp.cfg"}):
                    continue
                if entry.file_size > 8 * 1024 * 1024:
                    raise ValueError(f"Unexpectedly large text asset in {path.name}: {key}")
                # Token syntax is ASCII. Single-byte decoding keeps legacy
                # language files lossless for scanning, including double CRLF.
                body = archive.read(entry).decode("latin1").replace("\r\r\n", "\n")
                selected[key] = (f"{folder.name}/{path.name}", body)
    if not selected:
        raise ValueError(f"No game resources found in {folder}")
    return selected


def strings(source):
    record = {}
    for line in source.splitlines():
        match = FIELD.match(line)
        if not match:
            continue
        name, value = match.groups()
        if name.upper() == "REFERENCE":
            if record:
                yield record
            record = {"ref": value.split()[0].strip('"').upper()}
        elif record:
            record[name[5:].lower()] = value.strip('"')
    if record:
        yield record


def tokens(value):
    # Preserve order and multiplicity, including e.g. both key and weapon %s.
    return {
        "commands": [cmd.lower() for cmd in COMMAND.findall(value)],
        "formats": [fmt for fmt in FORMAT.findall(value) if fmt != "%%"],
    }


def scope(key):
    if key.startswith(("GMI_BAS_", "GMI_VEHICLE_", "GMI_GAME_", "GMI_MP_",
                       "MPSCRIPT_", "MPMENU_", "HQ_", "RE_", "CGAME_FOLLOW",
                       "CGAME_PRESSYESNO")):
        return "MP"
    if key.startswith(("GMI_CGAME_", "CGAME_", "EXE_")):
        return "shared"
    return "SP"


def prompts(files):
    rows = []
    for path, (archive, source) in sorted(files.items()):
        parts = path.split("/")
        if len(parts) != 3 or parts[0] != "localizedstrings":
            continue
        language, stem = parts[1], Path(path).stem
        for record in strings(source):
            key = f"{stem}_{record['ref']}".upper()
            english = record.get("english", "")
            translated = record.get(language)
            if translated == "#same":
                translated = english
            template = english or translated or ""
            # Avoid mistaking a counter, nickname or score for a button.
            if not (COMMAND.search(template) or "[%s]" in template or key in STATIC
                    or key in {"CGAME_PRESSYESNO", "BRECOURT_PICKUP_EXPLOSIVES",
                               "PATHFINDER_GRENADEHINT"}):
                continue
            original, actual = tokens(english), tokens(translated or "")
            problems = []
            if not english:
                problems.append("no_reference")
            if not translated:
                problems.append("no_translation")
            if english and translated:
                for field in ("commands", "formats"):
                    if original[field] != actual[field]:
                        problems.append(field)
            rows.append(dict(key=key, language=language, archive=archive, scope=scope(key),
                             reference=original, localized=actual, mismatches=problems))
    return rows


def clean(source):
    return COMMENTS.sub(lambda m: m[0] if m[0].startswith('"') else " ", source)


def bindings(files, mode):
    """Inventory menu bindings and default commands, never user config files."""
    index = "ui_mp/menus.txt" if mode == "MP" else "ui/menus.txt"
    config = "default_mp.cfg" if mode == "MP" else "default.cfg"
    missing = [key for key in (index, config) if key not in files]
    menu_source = clean(files.get(index, ("", ""))[1])
    paths = re.findall(r'(?i)\bloadmenu\s*\{\s*"([^"]+/options_[\w]+\.menu)"', menu_source)
    menu = {}
    for path in sorted(set(path.lower() for path in paths)):
        if path not in files:
            if Path(path).stem in {"options_move", "options_misc", "options_shoot",
                                  "options_look", "options_multi"}:
                missing.append(path)
            continue
        commands = []
        for item in ITEM.findall(clean(files[path][1])):
            if not re.search(r"(?i)\btype\s+ITEM_TYPE_BIND\b", item):
                continue
            if re.search(r'(?i)\bcvartest\s+"ui_multiplayer"', item):
                hidden = re.search(r'(?i)\bhidecvar\s*\{\s*"([01])"', item)
                shown = re.search(r'(?i)\bshowcvar\s*\{\s*"([01])"', item)
                flag = "1" if mode == "MP" else "0"
                if (hidden and hidden[1] == flag) or (shown and shown[1] != flag):
                    continue
            match = re.search(r'(?i)\bcvar\s+"([+\w .-]+)"', item)
            if match:
                commands.append(match[1].lower())
        if commands:
            menu[path] = sorted(set(commands))
    raw = clean(files.get(config, ("", ""))[1])
    defaults = {a.lower() for match in re.findall(
        r'(?im)^\s*bind\s+\S+\s+(?:"([+\w .-]+)"|([+\w.-]+))', raw) for a in match if a}
    return dict(menu=menu, defaults=sorted(defaults), missing_files=missing)


def scripts(files):
    calls = {}
    for path, (_, source) in sorted(files.items()):
        if not path.endswith(".gsc") or "getkeybinding" not in source.lower():
            continue
        counts = Counter((cmd or "<dynamic>").lower() for cmd in BIND.findall(clean(source)))
        if counts:
            calls[path] = dict(counts)
    return calls


def audit(root):
    result = {"schema": 1, "clients": {}, "packages": {}}
    base = load_files(root / "main")
    for folder in ("main", "uo"):
        if folder == "uo" and not (root / folder).is_dir():
            continue
        own = base if folder == "main" else load_files(root / folder)
        files = base | own
        candidates = prompts(files)
        calls = scripts(own)
        result["packages"][folder] = dict(prompts=prompts(own), script_calls=calls)
        for mode in ("SP", "MP"):
            client = ("CoD" if folder == "main" else "CoDUO") + mode
            rows = [row for row in candidates if row["scope"] in (mode, "shared")]
            # Do not count original campaign missions as UO levels. Keep base
            # common HUD and tutorial resources available for shared calls.
            if folder == "uo" and mode == "SP":
                rows = [r for r in rows if r["archive"].startswith("uo/")
                        or r["key"].startswith(("SCRIPT_", "EXE_", "MENU_", "CGAME_"))]
            details = bindings(files, mode)
            details["languages"] = {}
            for language in sorted({r["language"] for r in rows}):
                localized = [row for row in rows if row["language"] == language]
                details["languages"][language] = {
                    "candidates": len(localized),
                    "mismatches": sorted(r["key"] for r in localized if r["mismatches"]),
                }
            result["clients"][client] = details
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--json", metavar="FILE", help="use - for JSON on stdout")
    parser.add_argument("--strict", action="store_true", help="exit 1 for marker or input gaps")
    args = parser.parse_args()
    root = args.game.resolve()
    try:
        result = audit(root)
        if args.json:
            payload = json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
            if args.json == "-":
                sys.stdout.write(payload)
            else:
                report = Path(args.json).resolve()
                if report.is_relative_to(root) or report.suffix.lower() != ".json":
                    parser.error("Choose a .json file outside the game directory")
                report.write_text(payload, encoding="utf8", newline="\n")
    except (OSError, BadZipFile, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    failed = False
    for client, details in result["clients"].items():
        menus = details["menu"]
        languages = details["languages"]
        failed |= bool(details["missing_files"] or not menus or not languages)
        failed |= any(lang["mismatches"] for lang in languages.values())
        if args.json == "-":
            continue
        print(f"{client}: {sum(map(len, menus.values()))} menu bindings, "
              f"{len(details['defaults'])} default actions")
        for language, stats in languages.items():
            print(f"  {language}: {stats['candidates']} candidates, "
                  f"{len(stats['mismatches'])} mismatched keys")
        if details["missing_files"]:
            print("  Missing files:", ", ".join(details["missing_files"]))
    for folder, package in result["packages"].items():
        if args.json == "-":
            continue
        calls = sum(sum(v.values()) for v in package["script_calls"].values())
        gaps = Counter(p for row in package["prompts"] for p in row["mismatches"])
        print(f"{folder}: {calls} getKeyBinding calls, marker gaps {dict(gaps)}")
    return int(args.strict and failed)


if __name__ == "__main__":
    raise SystemExit(main())
