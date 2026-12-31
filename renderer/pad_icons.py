"""Pack the exported Adobe button sheet into native uncompressed TGA materials.

The design reference in pad_art/original/ReferenceHD.png is a byte-preserving
repack of NEXO BO1's BO1-Prompts.bgra and BO1-Controls.bgra, top mip only.
That project's credits include Kenney Input Prompts 1.5A (CC0).
https://kenney.nl/assets/input-prompts

Rows follow BO1's promptKeys and columns are physical positions. For instance,
A means the south face button even when the Nintendo artwork reads B. Only
the finished Adobe sheet is used in the game. Its extra row holds the plus.
"""
from functools import cache
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image


@cache
def _controls():
    """Ask the input mapper for each chord; never maintain a parallel layout."""
    source = r'''
#include "pad.hpp"
#include <cstdio>
const char* key(unsigned b) {
    switch (b) {
#define BUTTON(k) case pad::k: return #k
        BUTTON(Up); BUTTON(Down); BUTTON(Left); BUTTON(Right);
        BUTTON(Start); BUTTON(Back); BUTTON(LS); BUTTON(RS);
        BUTTON(LB); BUTTON(RB); BUTTON(LT); BUTTON(RT);
        BUTTON(A); BUTTON(B); BUTTON(X); BUTTON(Y);
    }
    return nullptr;
}
int main() {
    for (int mode=0; mode<4; ++mode) for (int skin=0; skin<3; ++skin) {
        pad::Settings s{skin,0,0,5,0,20,bool(mode&2),bool(mode&1)};
        for (int i=0; i<pad::Count; ++i) {
            auto binding=pad::binding(i,s);
            unsigned k=binding.keys;
            if (!k) continue;
            unsigned m=k&(pad::LB|pad::RB|pad::Back);
            if (m==k) m=0;
            if (!key(k^m) || (m && !key(m))) return 2;
            const char* gesture=binding.gesture==pad::Tap?"Tap":binding.gesture==pad::Hold?"Hold":"Direct";
            std::printf("%d %d %d %s %s%s%s\n",mode,skin,i,gesture,m?key(m):"",m?" ":"",key(k^m));
        }
    }
}
'''
    with tempfile.TemporaryDirectory(prefix="cod-pad-") as tmp:
        binary = Path(tmp) / 'keys.exe'
        subprocess.run(['i686-w64-mingw32-clang++', '-std=c++17', '-static',
                        '-I', Path(__file__).resolve().parents[1] / 'src',
                        '-x', 'c++', '-', '-o', binary], input=source.encode(), check=True)
        data = subprocess.check_output([binary], text=True)
    result, gestures = {}, {}
    for line in data.splitlines():
        mode, skin, slot, gesture, *keys = line.split()
        result[int(mode), int(skin), int(slot)] = tuple(keys)
        # All three layouts share gesture semantics even when keys swap.
        assert gestures.setdefault((int(mode), int(slot)), gesture) == gesture
    return result, gestures


def mappings():
    return _controls()[0]


def gesture(mode, slot):
    return _controls()[1][mode, slot]


BUTTONS = ('A', 'B', 'X', 'Y', 'Back', 'Start', 'LB', 'RB',
           'LT', 'RT', 'LS', 'RS', 'Up', 'Down', 'Left', 'Right')
SHEET = Path(__file__).resolve().parent / 'pad_art' / 'finished' / 'Controls.png'
CELL = 128
NAMES = ('Xbox 360', 'Xbox One', 'Xbox Series', 'DualShock 3', 'DualShock 4',
         'DualShock 4 V2', 'DualSense', 'DualSense Edge', 'Switch Pro', 'Joy-Con',
         'Switch 2 Pro', 'Joy-Con 2', 'Wii U Pro', 'Wii U GamePad', 'Steam Deck',
         'Steam Controller', 'Steam Controller 2')
MODELS = len(NAMES)


@cache
def _sheet(cell):
    """Keep straight alpha and original color bytes, including transparent pixels."""
    source = SHEET if cell == CELL else SHEET.with_name(f'Controls{cell}.png')
    width = cell * len(BUTTONS)
    with Image.open(source) as image:
        if (image.format != 'PNG' or image.mode != 'RGBA'
                or image.size != (width, cell * (MODELS + 1))):
            raise ValueError(f'{source} must be a {width}x{cell * (MODELS + 1)} RGBA PNG')
        pixels = image.tobytes('raw', 'BGRA')
    # Read bottom-up to match CoD's TGA convention. Keep only the cells in
    # memory after validation. A duplicated arrow makes a guide ambiguous.
    stride = width * 4
    sheet = {}
    for page in range(MODELS + 1):
        seen = {}
        for col, name in enumerate(BUTTONS if page < MODELS else ('Plus',)):
            start = page * cell * stride + col * cell * 4
            rows = tuple(pixels[start + y * stride:start + y * stride + cell * 4]
                         for y in reversed(range(cell)))
            if not any(any(line[3::4]) for line in rows):
                raise ValueError(f'Empty control {name} on row {page} of {source}')
            if rows in seen:
                raise ValueError(f'Identical {seen[rows]} and {name} on row {page} of {source}')
            seen[rows] = name
            sheet[page, name] = rows
    return sheet


def material(key):
    if key == 'Plus':
        return 'gfx/cdpad/cdplus'
    return f'gfx/cdpad/cd1btn{BUTTONS.index(key):02d}'


def _tga(width, height, rows):
    header = struct.pack('<BBB9xHHBB', 0, 0, 2, width, height, 32, 8)
    return header + b''.join(rows)


# Adobe supplies all eight levels. Unused space around and below the
# original 17 cells holds the smaller versions, without another draw call.
# edge, x, y, columns, standalone plus x, standalone plus y
BANKS = ((16, 128, 580, 24, 104, 192),
         (20, 128, 560, 19, 84, 192),
         (24, 128, 512, 16, 60, 192),
         (28,   0, 992, 18, 32, 192),
         (32,   0, 928, 16, 0, 192),
         (48,   0, 832, 10, 64, 128),
         (64,   0, 640, 8, 0, 128),
         (128,  0,   0, 4, 0, 0))


def header(path):
    table = ',\n'.join('    {' + ','.join(map(str, row)) + '}' for row in BANKS)
    path.write_text("static constexpr Bank banks[]={\n" + table + "\n};\n", encoding="ascii")


def textures():
    files = {}
    for key in (*BUTTONS, 'Plus'):
        plus = key == 'Plus'
        w, h = (128, 256) if plus else (512, 1024)
        data = bytearray(w * h * 4)
        for size, x, y, columns, px, py in BANKS:
            sheet = _sheet(size)
            for page in ([MODELS] if plus else range(MODELS)):
                left = px if plus else x + page % columns * size
                top = py if plus else y + page // columns * size
                start = 4 * ((h - top - size) * w + left)
                for i, line in enumerate(sheet[page, key]):
                    pos = start + i * w * 4
                    data[pos:pos+len(line)] = line
        files[material(key)+'.tga'] = _tga(w, h, [data])
    return files
