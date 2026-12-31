"""Controller pages for the shared CoD / United Offensive options menu.

The UI loads the options definition once. Select translated controls with
cl_language like the stock movement extension, without adding language packs.
"""
import re
import pad_icons


# cl_language order. Keep game encodings at the PK3 boundary. British English
# uses the English labels. Other action names are the user's own string table.
_EN = ("Gamepad", "Controller slot", "Button icons", "Button layout",
       "Swap sticks", "Look sensitivity", "Invert vertical look", "Dead zone",
       "Button guide", "Automatic", "Default", "Tactical", "Left-handed", "Run",
       "Off", "Always show icons")
_LANGUAGES = [
    ("ascii", _EN),
    ("cp1252", ("Manette", "Manette active", "Icônes", "Configuration",
                "Inverser les sticks", "Sensibilité", "Inverser l’axe vertical", "Zone morte",
                "Guide des touches", "Automatique", "Par défaut", "Tactique", "Gaucher", "Courir",
                "Désactivée", "Icônes permanentes")),
    ("cp1252", ("Controller", "Controller-Nr.", "Tastensymbole", "Tastenbelegung",
                "Sticks tauschen", "Blickempfindlichkeit", "Y-Achse umkehren", "Totzone",
                "Tastenübersicht", "Automatisch", "Standard", "Taktisch", "Linkshänder", "Rennen",
                "Aus", "Symbole immer an")),
    ("cp1252", ("Controller", "Controller attivo", "Icone dei tasti", "Schema comandi",
                "Scambia levette", "Sensibilità visuale", "Inverti asse verticale", "Zona morta",
                "Guida ai tasti", "Automatico", "Predefinito", "Tattico", "Mancino", "Corri",
                "Disattivato", "Icone sempre attive")),
    ("cp1252", ("Mando", "Mando activo", "Iconos de botones", "Distribución",
                "Intercambiar palancas", "Sensibilidad de vista", "Invertir eje vertical", "Zona muerta",
                "Guía de botones", "Automático", "Predeterminada", "Táctica", "Para zurdos", "Correr",
                "Desactivado", "Siempre con iconos")),
    ("ascii", _EN),
    ("cp1251", ("Геймпад", "Номер геймпада", "Значки кнопок", "Раскладка",
                "Поменять стики", "Чувствительность", "Инверсия по вертикали", "Мёртвая зона",
                "Назначение кнопок", "Авто", "Стандартная", "Тактическая", "Для левшей", "Бег",
                "Выкл.", "Всегда со значками")),
    ("cp1250", ("Kontroler", "Numer kontrolera", "Ikony przycisków", "Układ przycisków",
                "Zamień drążki", "Czułość widoku", "Odwróć oś pionową", "Martwa strefa",
                "Opis przycisków", "Auto", "Domyślny", "Taktyczny", "Dla leworęcznych", "Bieg",
                "Wyłączony", "Zawsze z ikonami")),
    ("cp949", ("게임패드", "컨트롤러 번호", "버튼 아이콘", "버튼 배치",
               "스틱 교체", "시점 감도", "수직축 반전", "데드존",
               "버튼 안내", "자동", "기본", "전술", "왼손잡이", "달리기",
               "끄기", "항상 아이콘 표시")),
    ("cp950", ("遊戲手把", "手把編號", "按鈕圖示", "按鈕配置",
               "交換搖桿", "視角靈敏度", "反轉垂直軸", "死區",
               "按鈕指南", "自動", "預設", "戰術", "左撇子", "奔跑",
               "停用", "一律顯示圖示")),
    ("cp932", ("ゲームパッド", "コントローラー番号", "ボタン記号", "ボタン配置",
               "スティック入れ替え", "視点感度", "上下反転", "デッドゾーン",
               "ボタンガイド", "自動", "標準", "タクティカル", "左利き", "走る",
               "オフ", "常にアイコン")),
    ("gbk", ("游戏手柄", "手柄编号", "按键图标", "按键布局",
             "交换摇杆", "视角灵敏度", "反转垂直轴", "死区",
             "按键指南", "自动", "默认", "战术", "左手模式", "奔跑",
             "禁用", "始终显示图标")),
    ("cp874", ("จอยเกม", "หมายเลขจอย", "ไอคอนปุ่ม", "รูปแบบปุ่ม",
               "สลับก้านควบคุม", "ความไวในการมอง", "กลับแกนแนวตั้ง", "เดดโซน",
               "คู่มือปุ่ม", "อัตโนมัติ", "ค่าเริ่มต้น", "ยุทธวิธี", "ถนัดซ้าย", "วิ่ง",
               "ปิด", "แสดงไอคอนเสมอ")),
]


def languages():
    for index, (codec, terms) in enumerate(_LANGUAGES):
        condition = f'cvarTest "cl_language" showCvar {{ "{index}" }}'
        yield index, condition, tuple(s.encode(codec).decode("latin1") for s in terms)


def insert(source, path):
    # Free one row *inside Controls* without displacing System or Language.
    # Keep both variants of Interact at identical coordinates as in the game.
    def shift(m):
        return m[1] + str(int(m[2]) - 15)

    source, count = re.subn(r'(rect\s+(?:385|400)\s+)(150|165|180|195|210)\b', shift, source)
    if count != 6:
        raise ValueError(f"Unexpected Controls layout in {path}")
    # The two original right columns disagree about their click widths.
    # Keep every child within x=620 on the 640-unit menu. The old Spanish
    # defaults links could extend to x=650 and be clipped on 4:3 displays.
    source = re.sub(r'rect\s+400\s+(\d+)\s+\d+\s+13\s+textalign\s+0\s+textscale\s+\.(?:3|29)\b',
                    r'rect 400 \1 220 13 textalign 0 textscale .26', source)
    # Move is closed by every sibling and the parent's onClose handler.
    source = re.sub(r'((?:close|open) options_move;)',
                    r'close cd_pad_weapons; close cd_pad_buttons; close cd_pad_settings; \1', source)
    start = source.rindex('itemDef', 0, source.index('"@MENU_LOOK"'))
    end = source.index('itemDef', start + 7)
    template = source[start:end].replace('open options_look;',
                                        'close options_look; open cd_pad_settings;')
    template = re.sub(r'rect\s+400\s+150\s+\d+\s+13', 'rect 400 210 220 13', template)
    at = source.rindex('itemDef', 0, source.index('"@MENU_SET_DEFAULT_CONTROLS"'))
    entries = []
    for i, lang, words in languages():
        entry = template.replace("name resume", f"name cd_gamepad{i} {lang}")
        entries.append(entry.replace('@MENU_LOOK', words[0]))
    source = source[:at] + ''.join(entries) + source[at:]
    # Including the pages here covers the translated MP root as well. The
    # expansion's MP equipment and campaign run key use different labels.
    folder = path.split('/')[0]
    end = source.rindex('}')
    return (source[:end] + '#include "ui/cd_pad_settings.menu"\n'
            + f'#include "{folder}/cd_pad_buttons.menu"\n' + source[end:])


_MOUSE = 'mouseEnter { play "mouse_over"; }'
_CLICK = 'play "mouse_click";'
_ROW = ('style WINDOW_STYLE_FILLED backcolor OPTIONS_CONTROL_BACKCOLOR '
        'forecolor OPTIONS_CONTROL_FORECOLOR visible 1')


def _panel(name, back, guide=False):
    # Same 360-unit panel, colours, font and frame as options_look. No modal
    # popup: the stock column on the right must still be selectable.
    page = {"cd_pad_settings":1, "cd_pad_buttons":2, "cd_pad_weapons":3}[name]
    out = [f'''menuDef {{
 name {name} fullScreen 0 rect OPTIONS_WINDOW_POS OPTIONS_WINDOW_SIZE
 focusColor UI_FOCUS_COLOR soundloop ""
 onOpen {{ setCvar cd_capture "0"; setCvar cd_hover "0"; setCvar cd_padPage "{page}"; setCvar cd_padRow "0"; }}
 onClose {{ setCvar cd_padPage "0"; setCvar cd_padRow "0"; }}
 onESC {{ {back} }}
 itemDef {{ name pad_background rect 0 0 OPTIONS_WINDOW_SIZE
 style WINDOW_STYLE_FILLED border 1 bordercolor .5 .5 .5 .5
 backcolor OPTIONS_WINDOW_BACKCOLOR visible 1 decoration }}
 itemDef {{ name pad_header rect 60 2 240 32 {_ROW} decoration }}
 itemDef {{ name pad_category type ITEM_TYPE_TEXT text "@MENU_OPTIONS_CONTROLS"
 rect 60 {3 if guide else 10} 240 14 textscale .23 textalign 1 textalignx 120 textaligny 12
 forecolor .75 .75 .75 1 visible 1 decoration }}
''']
    # Base MP admits 128 items per menu. The settings page already uses 117
    # translated widgets, leaving no room for another localized header.
    if guide:
        for i, lang, words in languages():
            out.append(f'''itemDef {{ name pad_title{i} type ITEM_TYPE_TEXT text "{words[8]}"
 rect 60 18 240 15 textscale .23 textalign 1 textalignx 120 textaligny 12
 forecolor 1 1 1 .9 visible 1 decoration {lang} }}
''')
    return out


def _button(name, y, label, command, condition=''):
    row = 9 if name.startswith("pad_map") else 10
    return f'''itemDef {{ name {name} type ITEM_TYPE_BUTTON text "{label}"
 onFocus {{ setCvar cd_padRow "{row}"; }}
 rect 5 {y} 350 16 textalign 1 textalignx 175 textaligny 12 textscale .23
 {_ROW} {_MOUSE} action {{ {_CLICK} {command} }} {condition} }}
'''


def settings():
    back = 'close cd_pad_settings;'
    out = _panel('cd_pad_settings', back)
    for i, lang, w in languages():
        # Use the same YESNO and multi-select widgets as native video settings.
        # Each choice writes the numeric engine cvar, never a translated string.
        for row, (cvar, choices) in enumerate((
            ('cd_pad', enumerate((w[14], w[9], w[15]))),
            ('cd_padSlot', enumerate([w[9], '1', '2', '3', '4'])),
            ('cd_padHud', enumerate([w[9], *pad_icons.NAMES])),
            ('cd_padLayout', enumerate(w[10:13])),
            ('cd_padSticks', None),
            ('cd_padLook', [(n, str(n)) for n in range(1, 11)]),
            ('cd_padInvert', None),
            ('cd_padDead', [(n, f"{n}%") for n in range(10, 31, 5)]),
        )):
            control = 'type ITEM_TYPE_YESNO'
            options = ''
            if choices is not None:
                values = ' '.join(f'"{title}" {value}' for value, title in choices)
                control = 'type ITEM_TYPE_MULTI'
                options = 'cvarFloatList { ' + values + ' }'
            y = 43 + 25 * row + (10 if row >= 4 else 0)
            out.append(f'''itemDef {{ name {cvar}_{i} {control} text "{w[row]}:  " cvar "{cvar}" {options}
 rect 5 {y} 350 20 textalign ITEM_ALIGN_RIGHT textalignx 180 textaligny 14
 textscale OPTIONS_CONTROL_TXTSCALE {_ROW} {lang}
 onFocus {{ setCvar cd_padRow "{row+1}"; }}
 {_MOUSE} action {{ {_CLICK} }} }}
''')
        out.append(_button(f'pad_map{i}', 277, w[8], back + ' open cd_pad_buttons;', lang))
    # A live face-button preview has its own row between the options
    # and the guide link, regardless of the width of translated labels.
    for i, key in enumerate(('A', 'B', 'X', 'Y')):
        out.append(f'''itemDef {{ name cd_preview{i} style WINDOW_STYLE_SHADER
 rect {130+i*26} 251 22 22 background "{pad_icons.material(key)}" visible 1 decoration }}
''')
    out.append(_button('pad_done', 300, '@MENU_BACK', back))
    return ''.join(out) + '}\n'


def _guide(name, actions, mode):
    back = f'close {name}; open cd_pad_settings;'
    out = _panel(name, back, guide=True)
    for target, title, x in [('cd_pad_buttons', '@MENU_MOVE', 5),
                              ('cd_pad_weapons', '@MENU_SHOOT', 182)]:
        active = name == target
        attrs = ('decoration backcolor .25 .22 .15 .88 forecolor 1 .89 .61 1' if active
                 else f'backcolor OPTIONS_CONTROL_BACKCOLOR forecolor OPTIONS_CONTROL_FORECOLOR {_MOUSE} onFocus {{ setCvar cd_padRow "9"; }} '
                      f'action {{ {_CLICK} close {name}; open {target}; }}')
        out.append(f'''itemDef {{ name tab_{target} type ITEM_TYPE_BUTTON text "{title}"
 rect {x} 40 173 16 textalign 1 textalignx 86 textaligny 12 textscale .23
 style WINDOW_STYLE_FILLED visible 1 {attrs} }}
''')
    # A fine brass rule follows the active tab. Keep the game font,
    # column rhythm and thin transparent frame used by Options.
    tab_x = 5 if name == 'cd_pad_buttons' else 182
    out.append(f'''itemDef {{ name cd_tab_rule rect {tab_x} 55 173 1
 style WINDOW_STYLE_FILLED backcolor .82 .69 .41 .9 visible 1 decoration }}
''')
    # Values come from the input mapper. They stay accurate after changes to
    # controller family or layout without maintaining a second mapping here.
    # Symmetric insets between tab bottom (56) and Back (302). An even
    # pitch keeps the 258-unit symbol axis on whole coordinates at all sizes.
    pitch = min(24, 235 // len(actions)) & ~1
    height = pitch - 2
    top = (56 + 302 - (pitch * len(actions) - 2)) // 2
    for index, (buttons, title) in enumerate(actions):
        slots = buttons if isinstance(buttons, tuple) else (buttons,)
        slot = slots[0]
        y = top + pitch * index
        baseline = height // 2 + 4
        # These four stock keys lack the two trailing spaces present on
        # the other native strings. Align the ink, including the MP rows.
        tight = ('@KEY_PAUSE', '@MENU_QUICK_CHAT', '@MENU_VOTE_YES', '@MENU_VOTE_NO')
        edge = 198 if title in tight else 203
        captions = [(0, '', title)] if title else [(i, test, words[13] + ':  ')
                                                  for i, test, words in languages()]
        for i, test, caption in captions:
            out.append(f'''itemDef {{ name pad_action{slot}_{i} type ITEM_TYPE_TEXT text "{caption}"
 rect 5 {y} 350 {height} textalign ITEM_ALIGN_RIGHT textalignx {edge} textaligny {baseline}
 textscale .21 {_ROW} decoration {test} }}
''')
        gesture = pad_icons.gesture(mode, slot)
        # The two Next bindings share a row. A slash means either button,
        # while a plus between the icons still denotes a chord.
        if len(slots) == 2:
            assert all(pad_icons.gesture(mode, s) == 'Direct' for s in slots)
            out.append(f'''itemDef {{ name pad_or{slot} type ITEM_TYPE_TEXT text "/"
 rect {258-height//2} {y} {height} {height} textalign 1 textalignx {height//2} textaligny {baseline}
 textscale .21 forecolor 1 .89 .61 1 visible 1 decoration }}
''')
        if gesture != "Direct":
            out.append(f'''itemDef {{ name pad_gesture{slot} type ITEM_TYPE_TEXT cvar "cd_pad{gesture}"
 rect 275 {y} 76 {height} textalign 0 textalignx 0 textaligny {baseline}
 textscale .20 forecolor 1 .89 .61 1 visible 1 decoration }}
''')
        # Keep common pieces in a single menu item. The native renderer
        # selects the model cell in each material on every draw.
        icons = {}
        for layout in range(3):
            for i, action in enumerate(slots):
                keys = pad_icons.mappings()[mode, layout, action]
                assert len(slots) == 1 or len(keys) == 1
                pieces = keys if len(keys) == 1 else (keys[0], 'Plus', keys[1])
                offset = 2*i - 1 if len(slots) == 2 else -(len(pieces) // 2)
                for pos, key in enumerate(pieces):
                    icons.setdefault((action, pos, offset + pos, key), []).append(layout)
        for (action, pos, offset, key), layouts in icons.items():
            test = ''
            if len(layouts) == 1:
                test = f'cvarTest "cd_padSkin" showCvar {{ "{layouts[0]}" }}'
            elif len(layouts) == 2:
                missing = next(n for n in range(3) if n not in layouts)
                test = f'cvarTest "cd_padSkin" hideCvar {{ "{missing}" }}'
            x = 258 - height // 2 + offset * pitch
            out.append(f'''itemDef {{ name pad_value{action}_{pos}_{key} style WINDOW_STYLE_SHADER
 rect {x} {y} {height} {height} background "{pad_icons.material(key)}" visible 1 decoration
 {test} }}
''')
    out.append(_button('pad_return', 302, '@MENU_BACK', back))
    return ''.join(out) + '}\n'


def buttons(expansion, multiplayer):
    movement = [(0, '@MENU_STANDJUMP'), (1, '@MENU_CROUCH'), (10, '@MENU_PRONE'),
                (8, '@MENU_LEAN_LEFT'), (9, '@MENU_LEAN_RIGHT')]
    if expansion:
        movement.append((14, '@GMI_MENU_SPRINT'))
    elif not multiplayer:
        movement.append((14, None))  # Base campaign only, +cd_run.
    movement.extend([(2, '@MENU_USE'), (12, '@MENU_SHOW_OBJECTIVES_SCORES')])
    if multiplayer:
        movement.append((23, '@MENU_QUICK_CHAT'))
        if expansion:
            movement.append((24, '@GMI_MENU_MAP'))
        movement.extend([(25, '@MENU_VOTE_YES'), (26, '@MENU_VOTE_NO')])
    movement.append((13, '@KEY_PAUSE'))
    weapons = [(6, '@MENU_ATTACK'), (5, '@MENU_AIM_DOWN_THE_SIGHT'),
               (7, '@MENU_MELEE_ATTACK'), (19, '@MENU_RELOAD_WEAPON'),
               (11, '@MENU_CHANGE_RATE_OF_FIRE'), (15, '@MENU_PREVIOUS_WEAPON'),
               ((27, 3), '@MENU_NEXT_WEAPON'), (20, '@MENU_SELECT_FIRST_WEAPON'),
               (21, '@MENU_SELECT_SECOND_WEAPON'), (22, '@MENU_SELECT_PISTOL'),
               (4, '@MENU_SELECT_GRENADE')]
    if expansion and multiplayer:
        weapons.extend([(16, '@GMI_MENU_SELECT_SMOKE'), (17, '@GMI_MENU_SELECT_SATCHEL'),
                        (18, '@GMI_MENU_SELECT_BINOCULARS')])
    mode = 2*int(expansion) + int(multiplayer)
    return _guide('cd_pad_buttons', movement, mode) + _guide('cd_pad_weapons', weapons, mode)


def panels(folder):
    return {**pad_icons.textures(),
            'ui/cd_pad_settings.menu': settings().encode('latin1'),
            'ui/cd_pad_buttons.menu': buttons(folder == 'uo', False).encode('latin1'),
            'ui_mp/cd_pad_buttons.menu': buttons(folder == 'uo', True).encode('latin1')}


def live_prompt(source, mission):
    # StringEd expands these labels when a menu loads. Only the alternate
    # caption should stay dynamic. Leave the full-screen click target intact.
    ref = 'MENU_CLICK_TO_START_THE_MISSION' if mission else 'MPMENU_CLICK_TO_CONTINUE'
    match = re.search(r'\btext\s+"@'+ref+r'"', source, re.I)
    if not match:
        return source
    start = source.rindex('itemDef', 0, match.start())
    end = source.index('}', match.end())
    original = source[start:end]
    assert 'decoration' in original and 'action' not in original
    pad = original[:match.start()-start] + 'cvar "cd_padAccept"' + original[match.end()-start:]
    pad = re.sub(r'\bname\s+\w+', 'name cd_padHint', pad)
    pad = re.sub(r'\btype\s+ITEM_TYPE_BUTTON', 'type ITEM_TYPE_TEXT', pad)
    # The pad hint contains only the localized verb. Keep its icon and
    # caption separate at fixed anchors so wide captions cannot cover it.
    if mission:
        pad = re.sub(r'\btextalign\s+1\b', 'textalign 0', pad)
        pad = re.sub(r'\btextalignx\s+320\b', 'textalignx 273', pad)
        pad = re.sub(r'\btextscale\s+0\.5\b', 'textscale .4', pad)
        pad = re.sub(r'\brect\s+0\s+445\s+640\s+45\b', 'rect 0 445 640 35', pad)
        pad = re.sub(r'\btextaligny\s+28\b', 'textaligny 25', pad)
        rect = '239 450 26 26'
    else:
        pad = re.sub(r'\borigin\s+ORIGIN_CLICKTOCONTINUE', 'origin 512 374', pad)
        rect = '518 361 16 16'
    icon = f'''itemDef {{ name cd_padHintIcon style WINDOW_STYLE_SHADER
 rect {rect} background "{pad_icons.material('A')}" visible 1 decoration
 cvarTest "cd_padActive" showCvar {{ "1" }} }}
'''
    return (source[:end] + 'cvarTest "cd_padActive" hideCvar { "1" }\n}\n'
            + pad + 'cvarTest "cd_padActive" showCvar { "1" }\n}\n' + icon + source[end+1:])
