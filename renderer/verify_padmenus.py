"""Check the generated PK3 menus without starting the game or changing binds."""
from pathlib import Path
import re
import struct
import sys
import zipfile

from PIL import Image

import padmenus
import pad_icons


CHOICES = {
    "cd_pad": range(3), "cd_padSlot": range(5), "cd_padHud": range(18),
    "cd_padLayout": range(3), "cd_padSticks": None, "cd_padLook": range(1, 11),
    "cd_padInvert": None, "cd_padDead": range(10, 31, 5),
}


def read_items(menu, lang):
    # Braces in a double-byte character (e.g. Shift-JIS ボ) are not tokens.
    menu = re.sub(r'"[^"]*"', lambda m: m[0].replace('{', '_').replace('}', '_'), menu)
    assert menu.count('{') == menu.count('}')
    items = re.findall(r'\bitemDef\s*\{((?:[^{}]|\{[^{}]*\})*)\}', menu)
    assert len(items) == menu.count("itemDef") <= 128
    visible = {}
    for item in items:
        test = re.search(r'cvarTest "cl_language" showCvar \{ "(\d+)" \}', item)
        if test and int(test[1]) != lang:
            continue
        name = re.search(r'\bname\s+(\w+)', item)[1]
        assert name not in visible
        visible[name] = item
    return visible


def bounds(item):
    result = re.search(r'\brect\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)', item)
    assert result, item
    x, y, width, height = map(int, result.groups())
    assert 0 <= x < x + width <= 360 and 0 <= y < y + height <= 325
    return y, y + height


def verify_atlas(files):
    # Check Adobe margins, centre, levels and bottom-up layout separately
    # from the packer. Also reject UV collisions and writes out of bounds.
    keys = 'A B X Y Back Start LB RB LT RT LS RS Up Down Left Right Plus'.split()
    assert list(pad_icons.BUTTONS) == keys[:-1]
    for k, name in enumerate(keys):
        plus = k == 16
        stem = 'cdplus' if plus else f'cd1btn{k:02d}'
        path = f'gfx/cdpad/{stem}.tga'
        data = files[path]
        w, h, depth, desc = struct.unpack_from('<HHBB', data, 12)
        assert data[:3] == bytes((0, 0, 2)) and (depth, desc) == (32, 8)
        assert (w, h) == ((128, 256) if plus else (512, 1024))
        assert len(data) == 18 + w * h * 4
        occupied = []
        for size, x, y, columns, px, py in pad_icons.BANKS:
            file = pad_icons.SHEET.with_name('Controls'+(str(size) if size != 128 else '')+'.png')
            with Image.open(file) as im:
                assert im.size == (16 * size, 18 * size) and im.mode == 'RGBA'
                src = im.tobytes('raw', 'BGRA')
            for cell in range(1 if plus else 17):
                left = px if plus else x + size * (cell % columns)
                top = py if plus else y + size * (cell // columns)
                assert 0 <= left <= w - size and 0 <= top <= h - size
                assert all(left+size <= a or a+r <= left or top+size <= b or b+r <= top
                           for a,b,r in occupied), (name, size, cell)
                occupied.append((left, top, size))
                row, col = (17, 0) if plus else (cell, k)
                margins = [size] * 4
                for line in range(size):
                    offset = 18 + 4*((h-top-1-line)*w + left)
                    start = 4 * ((row*size+line)*16*size + col*size)
                    expected = src[start:start + size*4]
                    assert data[offset:offset+size*4] == expected, (path, cell, line, size)
                    alpha = expected[3::4]
                    if any(alpha):
                        margins[0] = min(margins[0],len(alpha)-len(alpha.lstrip(b"\0")))
                        margins[1] = min(margins[1],len(alpha)-len(alpha.rstrip(b"\0")))
                        margins[2] = min(margins[2],line)
                        margins[3] = min(margins[3],size-1-line)
                l,r,t,b = margins
                assert max(margins) < size
                if size==128:
                    assert min(margins)>=9 and max(abs(l-r),abs(b-t))<=1, (name, cell, margins)


def verify_symbols(rows, item, slot, mode, layout, offset=0):
    keys = pad_icons.mappings()[mode, layout, slot]
    expected = keys if len(keys) == 1 else (keys[0], 'Plus', keys[1])
    active = {}
    for name, value in rows.items():
        if not name.startswith(f'pad_value{slot}_'):
            continue
        test = re.search(r'cvarTest "cd_padSkin" (show|hide)Cvar \{ "(\d+)" \}', value)
        if test and (test[1] == 'show') != (layout == int(test[2])):
            continue
        pos = int(name.split('_')[2])
        assert pos not in active
        active[pos] = value
    assert set(active) == set(range(len(expected)))
    label_edge = 5 + int(re.search(r'textalignx (\d+)', item)[1])
    assert label_edge == (203 if slot in (13,23,25,26) else 208)
    end = label_edge
    for pos, key in enumerate(expected):
        value = active[pos]
        assert 'WINDOW_STYLE_SHADER' in value and 'decoration' in value
        assert bounds(value) == bounds(item)
        assert f'background "{pad_icons.material(key)}"' in value
        x, _, w, h = map(int, re.search(r'rect (\d+) (\d+) (\d+) (\d+)', value).groups())
        assert w == h and x >= end + (2 if pos else 12)
        assert f'textaligny {h // 2 + 4}' in item
        if pos == 0:
            left = x
        end = x + w
    assert left + end == 2 * (258 + offset * (h + 2))
    gesture = rows.get(f"pad_gesture{slot}")
    expected_gesture = {1:"Tap", 2:"Hold", 10:"Hold", 15:"Tap", 19:"Tap"}.get(slot)
    if expected_gesture:
        assert gesture and f'cvar "cd_pad{expected_gesture}"' in gesture
        assert bounds(gesture) == bounds(item) and f'textaligny {h // 2 + 4}' in gesture
        assert int(re.search(r'rect (\d+)', gesture)[1]) >= end + 6
    else:
        assert gesture is None


def verify_end_screen(source, folder, victory):
    # Native screens reuse item names and include arbitrary action scripts.
    # Inspect only the extra hints and leave the original buttons clickable.
    active = 'cd_padVictory' if victory else 'cd_padActive'
    verbs = ('Select',) if victory else ('Select', 'Back')
    hints = [block for block in source.split('itemDef') if re.match(r'\s*\{\s*name cd_end', block)]
    assert len(hints) == 2 * len(verbs)
    assert source.count('itemDef') <= 128
    assert re.search(r'name\s+continue\s+rect\s+25[06]\s+440\s+\d+\s+16\s+type\s+ITEM_TYPE_BUTTON', source)
    assert re.search(r'text\s+"@MENU_MAIN_MENU"', source)
    if not victory:
        assert re.search(r'onESC\s*\{\s*open\s+main\s*;?\s*\}', source, re.I)
        assert 'exec "loadgame_continue"' in source
    elif folder == 'uo':
        assert 'cvarTest "cl_movieplaying"' in source and '"@GMI_MENU_SKIP_TO_BRIEFING"' in source
    fade = re.search(r'itemDef\s*\{\s*name\s+fadebox\b', source, re.I).start()
    right = 0
    for i, verb in enumerate(verbs):
        icon, text = hints[2*i:2*i+2]
        assert f'name cd_end{verb}Icon style WINDOW_STYLE_SHADER' in icon
        assert f'background "gfx/cdpad/cd1btn0{i}"' in icon
        assert f'name cd_end{verb} type ITEM_TYPE_TEXT cvar "cd_pad{verb}"' in text
        for item in (icon, text):
            assert f'decoration cvarTest "{active}" showCvar {{ "1" }}' in item
            assert 'action' not in item and source.index(item) < fade
            x, y, w, h = map(int, re.search(r'rect (\d+) (\d+) (\d+) (\d+)', item).groups())
            assert right + 3 <= x and 0 < w and x + w < 250
            assert y <= 440 and 456 <= y + h <= 480
            if item == icon:
                assert w == h
            right = x + w


def verify(folder, z):
    def read(path):
        return z.read(path).decode("latin1")

    verify_end_screen(read('ui/victoryscreen.menu'), folder, True)
    verify_end_screen(read('ui/deadscreen.menu'), folder, False)
    prompts = [n for n in z.namelist() if re.fullmatch(r'ui_mp/scriptmenus/(?:\w+/)?serverinfo_\w+\.menu',n)]
    assert len(prompts) >= (9 if folder == 'uo' else 6)
    for path in ['ui/pregame.menu']+prompts:
        source = read(path)
        assert source.count('cvar "cd_padAccept"') == 1, path
        assert source.count('cvarTest "cd_padActive" hideCvar { "1" }') == 1
        assert source.count('cvarTest "cd_padActive" showCvar { "1" }') == 2
        assert source.count('background "gfx/cdpad/cd1btn00"') == 1
        assert 'name cd_padHintIcon style WINDOW_STYLE_SHADER' in source
        icon = source.split('name cd_padHintIcon')[1]
        x, y, w, h = map(int, re.search(r'rect (\d+) (\d+) (\d+) (\d+)', icon).groups())
        assert w == h
        if path == 'ui/pregame.menu':
            assert 'rect 0 445 640 35' in source and 'textalignx 273' in source
            assert 445 + 4 <= y < y + h <= 480 - 4 and x + w + 8 <= 273
        else:
            # Native game-type window horizontal separators at 358 and 379.
            assert 'origin 512 374' in source
            assert 359 + 2 <= y < y + h <= 379 - 2 and 512 + 6 <= x < x + w <= 539 - 5
        assert ('"@MENU_CLICK_TO_START_THE_MISSION"' if path=='ui/pregame.menu' else '"@MPMENU_CLICK_TO_CONTINUE"') in source
    panels = padmenus.panels(folder)
    for path, expected in panels.items():
        assert z.read(path) == expected, path
        if not path.endswith('.tga'):
            assert len(expected) < 65536, path
    verify_atlas(panels)
    settings = read('ui/cd_pad_settings.menu')
    for client in ("ui", "ui_mp"):
        mode = 2*int(folder=='uo') + int(client=='ui_mp')
        options = read(f'{client}/options.menu')
        for row in (150,165,180,195,210,225,260,275,290,305,320,335):
            assert f'rect 400 {row} 220 13 textalign 0 textscale .26' in options, (folder, client, row)
        assert '#include "ui/cd_pad_settings.menu"' in options
        assert f'#include "{client}/cd_pad_buttons.menu"' in options
        assert 'close cd_pad_weapons; close cd_pad_buttons; close cd_pad_settings;' in options
        guide = read(f'{client}/cd_pad_buttons.menu').split('menuDef')[1:]
        assert len(guide) == 2
        expected = set(range(23)) | {27}
        keys = pad_icons.mappings()
        for skin in range(3):
            modifier, forward = ('RB', 'LB') if skin == 2 else ('LB', 'RB')
            assert keys[mode, skin, 15] == (modifier,)
            assert keys[mode, skin, 27] == (forward,)
            assert keys[mode, skin, 3] == ('Y',)
            assert keys[mode, skin, 4] == (modifier, 'Up')
            if mode == 3:
                assert keys[mode, skin, 16] == (modifier, 'Down')
            if client == 'ui_mp':
                assert keys[mode, skin, 23] == (modifier, 'RS' if skin == 2 else 'LS')
                if folder == 'uo':
                    assert keys[mode, skin, 24] == (modifier, 'LS' if skin == 2 else 'RS')
                assert keys[mode, skin, 25] == ('Back', 'A')
                assert keys[mode, skin, 26] == ('Back', 'B')
        if client == 'ui_mp':
            expected.update((23, 25, 26))
            if folder == 'uo':
                expected.add(24)
        if client == 'ui' or folder == 'main':
            expected -= {16, 17, 18}
        if folder == 'main' and client == 'ui_mp':
            expected.remove(14)
        for lang, _, terms in padmenus.languages():
            # Only one active gamepad row, above the native defaults action.
            entries = [block for block in options.split('itemDef')
                       if f'name cd_gamepad{lang} ' in block]
            assert len(entries) == 1
            assert f'text "{terms[0]}"' in entries[0]
            assert 'rect 400 210 220 13' in entries[0] and 'open cd_pad_settings;' in entries[0]
            assert 'rect 400 225 ' in options and options.count('rect 400 195 ') == 2
            controls = read_items(settings, lang)
            previous = 34
            for row, (key, choices) in enumerate(CHOICES.items(), 1):
                item = controls[f'{key}_{lang}']
                assert f'cvar "{key}"' in item
                assert f'onFocus {{ setCvar cd_padRow "{row}"; }}' in item
                assert 'setCvar cd_padPage "1";' in settings and 'setCvar cd_padPage "0";' in settings
                if choices is None:
                    assert "type ITEM_TYPE_YESNO" in item
                else:
                    assert "type ITEM_TYPE_MULTI" in item
                    values = [int(n) for n in re.findall(r'"[^"]*"\s+(\d+)', item.split("cvarFloatList {")[1].split('}')[0])]
                    assert values == list(choices), (key, lang, values)
                    if key == "cd_pad":
                        labels = (terms[14], terms[9], terms[15])
                        assert row == 1 and len(set(labels)) == 3 and all(labels)
                        assert f'text "{terms[0]}:  "' in item
                        for index, label in enumerate(labels):
                            assert f'"{label}" {index}' in item, (lang, index)
                        if lang == 4:
                            assert terms[0] == "Mando"
                            assert labels == ("Desactivado", "Automático", "Siempre con iconos")
                    if key == "cd_padHud":
                        assert len(pad_icons.NAMES) == 17
                        for index, model in enumerate((terms[9], *pad_icons.NAMES)):
                            assert f'"{model}" {index}' in item
                top, bottom = bounds(item)
                assert top > previous
                previous = bottom
            assert 'open cd_pad_buttons;' in controls[f'pad_map{lang}']
            for i in range(4):
                item=controls[f'cd_preview{i}']
                assert f'rect {130+26*i} 251 22 22' in item
                assert f'gfx/cdpad/cd1btn0{i}' in item
                top, bottom=bounds(item)
                assert previous + 3 <= top < bottom <= bounds(controls[f'pad_map{lang}'])[0]-4
            slots = set()
            for page, other in zip(guide, ('cd_pad_weapons', 'cd_pad_buttons')):
                rows = read_items(page, lang)
                assert 'open cd_pad_settings;' in rows["pad_return"]
                assert f'open {other};' in rows['tab_' + other]
                previous = 56
                first = None
                for name, item in rows.items():
                    if not name.startswith("pad_action"):
                        continue
                    slot = int(name.split('_')[1][6:])
                    assert slot not in slots
                    slots.add(slot)
                    top, bottom = bounds(item)
                    if slot == 27:
                        assert 3 not in slots and 'text "@MENU_NEXT_WEAPON"' in item
                        slots.add(3)
                        divider = rows['pad_or27']
                        assert 'text "/"' in divider and bounds(divider) == (top, bottom)
                        h = bottom - top
                        assert f'rect {258-h//2} {top} {h} {h} textalign 1 textalignx {h//2}' in divider
                        for skin in range(3):
                            verify_symbols(rows, item, 27, mode, skin, -1)
                            verify_symbols(rows, item, 3, mode, skin, 1)
                    else:
                        for skin in range(3):
                            verify_symbols(rows, item, slot, mode, skin)
                    assert previous < top < bottom < bounds(rows['pad_return'])[0]
                    if first is None:
                        first = top
                    else:
                        assert top == previous + 2
                    previous = bottom
                assert first - 56 == bounds(rows['pad_return'])[0] - previous >= 5
            assert slots == expected, (folder, client, lang, slots ^ expected)
    # The MP menu loader also looks up each installed language directory.
    localized = [n for n in z.namelist() if re.fullmatch('ui_mp/[^/]+/options.menu', n)]
    assert len(localized) == 13
    for path in localized:
        translated = read(path)
        assert '#include "ui_mp/cd_pad_buttons.menu"' in translated
        assert translated.count('open cd_pad_settings;') == 13


if __name__ == '__main__':
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / 'Juego'
    for folder in ('main', 'uo'):
        with zipfile.ZipFile(root / folder / 'zzzz_display.pk3') as archive:
            verify(folder, archive)
        print(f'{folder}: controller menu checks passed for SP and MP in 13 language slots')
