"""Build in a fresh staging tree. Only read from the supplied game directory."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("game", type=Path, help="Stock Deluxe Edition directory with both games")
args = parser.parse_args()
game = args.game.resolve(strict=True)
if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
    parser.error("Run with Python assertions enabled.")
if game == root or game in root.parents or root / "out" in game.parents:
    parser.error("Keep the game and build output separate.")
os.environ["COD1_GAME_ROOT"] = str(game)
out = root / "out"
out.mkdir(exist_ok=True)
stage = Path(tempfile.mkdtemp(prefix="build-", dir=out))
for directory in ("renderer", "installer", "src"):
    shutil.copytree(root/directory, stage/directory,
                    ignore=shutil.ignore_patterns("__pycache__", "obj", "Juego", "*.exe", "*.pk3"))
renderer = stage/"renderer"
installer = stage/"installer"
for folder in ("main", "uo"):
    (renderer/"Juego"/folder).mkdir(parents=True)

def run(script, *params):
    subprocess.run([sys.executable, "-B", script.name, *params], cwd=script.parent, check=True)

run(installer/"package.py", "--icons")
run(renderer/"devices"/"build.py")
run(renderer/"compilar.py")
run(renderer/"verificar.py")
run(renderer/"window_test.py")
for binary in (renderer/"obj").glob("CoD*/CoD*.exe"):
    shutil.copyfile(binary, renderer/"Juego"/binary.name)
subprocess.run(["i686-w64-mingw32-clang++", "-std=c++17", "-static", "prueba_modos.cpp",
                "-o", "obj/modes.exe"], cwd=renderer, check=True)
subprocess.run([renderer/"obj/modes.exe"], check=True)
subprocess.run(["i686-w64-mingw32-clang++", "-std=c++17", "-static", "-O2", "test_pad.cpp",
                "-o", "obj/test_pad.exe"], cwd=renderer, check=True)
subprocess.run([renderer/"obj/test_pad.exe"], check=True)
run(renderer/"capas.py")
run(renderer/"menus12.py")
run(renderer/"verify_padmenus.py")
run(renderer/"test_prompt_formats.py",str(game))
run(installer/"package.py")
run(installer/"test.py")
for name in ("Call_of_Duty_Game_Patch_Setup.exe", "Call_of_Duty_Game_Patch_Setup.exe.sha256"):
    shutil.copyfile(installer/name, out/name)
shutil.copyfile(installer/"modes.png", out/"modes.png")
for icon in installer.glob("*.mode.ico"):
    shutil.copyfile(icon,out/icon.name)
print("Verified installer written to", out)
