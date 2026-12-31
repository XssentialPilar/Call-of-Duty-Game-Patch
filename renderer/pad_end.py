"""Controller hints for the campaign's two standard end-of-level menus."""
import re

import pad_icons


def _hint(button, verb, x, width, active):
    visible = f'visible 1 decoration cvarTest "{active}" showCvar {{ "1" }}'
    return f'''itemDef {{ name cd_end{verb}Icon style WINDOW_STYLE_SHADER
 rect {x} 438 24 24 background "{pad_icons.material(button)}" {visible} }}
itemDef {{ name cd_end{verb} type ITEM_TYPE_TEXT cvar "cd_pad{verb}"
 rect {x+27} 438 {width} 24 textfont UI_FONT_BIG textstyle ITEM_TEXTSTYLE_SHADOWEDMORE
 textalign ITEM_ALIGN_LEFT textalignx 0 textaligny 18 textscale .30
 forecolor .9 .9 .9 1 {visible} }}
'''


def prompts(source):
    # Only use the free left end of the stock button row. In United
    # Offensive, Skip occupies that space during the campaign films.
    screen = re.search(r'menuDef\s*\{\s*name\s+"(victoryscreen|deadscreen)"', source, re.I)
    fade = re.search(r'itemDef\s*\{\s*name\s+fadebox\b', source, re.I)
    if not screen or not fade or 'cd_endSelectIcon' in source:
        return source
    if not re.search(r'name\s+continue\s+rect\s+(?:250\s+440\s+140|256\s+440\s+128)'
                     r'\s+16\s+type\s+ITEM_TYPE_BUTTON\b', source, re.I):
        return source
    victory = screen[1].lower() == 'victoryscreen'
    active = 'cd_padVictory' if victory else 'cd_padActive'
    hints = _hint('A', 'Select', 24, 84, active)
    # B dispatches Escape. The victory menu has a clickable Main Menu
    # button but no Escape script. Keep the original input behavior.
    if not victory and re.search(r'onESC\s*\{\s*open\s+main\s*;?\s*\}', source, re.I):
        hints += _hint('B', 'Back', 144, 70, active)
    # Keep the native fade on top of the added decorations.
    return source[:fade.start()] + hints + source[fade.start():]
