"""Native non-parameterized instructions. Codes follow cl_language."""
from pathlib import Path

# The marker is substituted with the active button, never a physical PC key.
EN = ("Press % to start the mission", "Press % to continue", "Press % to skip", "Press % to respawn")
phrases = [
    ("ascii", EN),
    ("cp1252", ("Appuyez sur % pour commencer la mission", "Appuyez sur % pour continuer", "Appuyez sur % pour passer", "Appuyez sur % pour réapparaître")),
    ("cp1252", ("% drücken, um die Mission zu starten", "% drücken, um fortzufahren", "% drücken, um zu überspringen", "% drücken, um wieder einzusteigen")),
    ("cp1252", ("Premi % per iniziare la missione", "Premi % per continuare", "Premi % per saltare", "Premi % per rientrare in gioco")),
    ("cp1252", ("Pulsa % para iniciar la misión", "Pulsa % para continuar", "Pulsa % para omitir", "Pulsa % para reaparecer")),
    ("ascii", EN),
    ("cp1251", ("Нажмите %, чтобы начать задание", "Нажмите %, чтобы продолжить", "Нажмите %, чтобы пропустить", "Нажмите %, чтобы возродиться")),
    ("cp1250", ("Naciśnij %, aby rozpocząć misję", "Naciśnij %, aby kontynuować", "Naciśnij %, aby pominąć", "Naciśnij %, aby się odrodzić")),
    ("cp949", ("% 버튼을 눌러 임무 시작", "% 버튼을 눌러 계속", "% 버튼을 눌러 건너뛰기", "% 버튼을 눌러 부활")),
    ("cp950", ("按 % 開始任務", "按 % 繼續", "按 % 跳過", "按 % 重生")),
    ("cp932", ("% を押して任務を開始", "% を押して続行", "% を押してスキップ", "% を押してリスポーン")),
    ("gbk", ("按 % 开始任务", "按 % 继续", "按 % 跳过", "按 % 重生")),
    ("cp874", ("กด % เพื่อเริ่มภารกิจ", "กด % เพื่อดำเนินการต่อ", "กด % เพื่อข้าม", "กด % เพื่อเกิดใหม่")),
]


# PS faces, D-pad and four directions in the same code pages as cl_language.
BASE = ("Cross", "Circle", "Square", "Triangle", "D-pad", "Up", "Down", "Left", "Right")
terms = [
    BASE,
    ("Croix", "Rond", "Carré", "Triangle", "Croix dir.", "haut", "bas", "gauche", "droite"),
    ("Kreuz", "Kreis", "Quadrat", "Dreieck", "Steuerkr.", "oben", "unten", "links", "rechts"),
    ("Croce", "Cerchio", "Quadrato", "Triangolo", "Croce dir.", "su", "giù", "sinistra", "destra"),
    ("Cruz", "Círculo", "Cuadrado", "Triángulo", "Cruceta", "arriba", "abajo", "izq.", "der."),
    BASE,
    ("Крест", "Круг", "Квадрат", "Треугольник", "Крестовина", "вверх", "вниз", "влево", "вправо"),
    ("Krzyżyk", "Kółko", "Kwadrat", "Trójkąt", "Krzyżak", "w górę", "w dół", "w lewo", "w prawo"),
    ("엑스", "동그라미", "네모", "세모", "방향키", "위", "아래", "왼쪽", "오른쪽"),
    ("叉", "圓圈", "方塊", "三角", "方向鍵", "上", "下", "左", "右"),
    ("バツ", "マル", "四角", "三角", "方向キー", "上", "下", "左", "右"),
    ("叉", "圆圈", "方块", "三角", "方向键", "上", "下", "左", "右"),
    ("กากบาท", "วงกลม", "สี่เหลี่ยม", "สามเหลี่ยม", "ปุ่มทิศทาง", "ขึ้น", "ลง", "ซ้าย", "ขวา"),
]


# The physical south-button graphic is independent of language and layout.
accept = [
    ("Start mission", "Continue"), ("Lancer la mission", "Continuer"),
    ("Mission starten", "Weiter"), ("Inizia missione", "Continua"),
    ("Iniciar misión", "Continuar"), ("Start mission", "Continue"),
    ("Начать задание", "Продолжить"), ("Rozpocznij misję", "Kontynuuj"),
    ("임무 시작", "계속"), ("開始任務", "繼續"), ("ミッション開始", "続ける"),
    ("开始任务", "继续"), ("เริ่มภารกิจ", "ดำเนินการต่อ"),
]


# Campaign menu captions. Keep the verbs independent of the icon family.
navigation = [
    ("Select", "Back"), ("Sélectionner", "Retour"),
    ("Auswählen", "Zurück"), ("Seleziona", "Indietro"),
    ("Seleccionar", "Atrás"), ("Select", "Back"),
    ("Выбрать", "Назад"), ("Wybierz", "Wstecz"),
    ("선택", "뒤로"), ("選擇", "返回"), ("選択", "戻る"),
    ("选择", "返回"), ("เลือก", "กลับ"),
]


# Short guide captions and hold-only native multiplayer instructions.
# Keep both language variants of English in the engine's cl_language order.
_HELD = ("Tap", "Hold", "Hold % to skip", "Hold % to respawn")
gestures = [
    _HELD,
    ("Appuyer", "Maintenir", "Maintenez % pour passer", "Maintenez % pour réapparaître"),
    ("Drücken", "Halten", "% halten, um zu überspringen", "% halten, um wieder einzusteigen"),
    ("Premi", "Tieni premuto", "Tieni premuto % per saltare", "Tieni premuto % per rientrare in gioco"),
    ("Pulsar", "Mantener", "Mantén % para omitir", "Mantén % para reaparecer"),
    _HELD,
    ("Нажать", "Удерживать", "Удерживайте %, чтобы пропустить", "Удерживайте %, чтобы возродиться"),
    ("Naciśnij", "Przytrzymaj", "Przytrzymaj %, aby pominąć", "Przytrzymaj %, aby się odrodzić"),
    ("누르기", "길게 누르기", "% 버튼을 길게 눌러 건너뛰기", "% 버튼을 길게 눌러 부활"),
    ("輕按", "按住", "按住 % 跳過", "按住 % 重生"),
    ("押す", "長押し", "% を長押ししてスキップ", "% を長押ししてリスポーン"),
    ("轻按", "按住", "按住 % 跳过", "按住 % 重生"),
    ("กด", "กดค้าง", "กด % ค้างไว้เพื่อข้าม", "กด % ค้างไว้เพื่อเกิดใหม่"),
]


def header(path):
    def quote(text, encoding, markers=1):
        data = text.encode(encoding)
        assert data.count(b"%") == markers and len(data) + 24 < 128
        return '"' + ''.join(f'\\{c:03o}' for c in data) + '"'
    lines = [','.join(quote(t, codec) for t in row) for codec, row in phrases]
    assert len(phrases)==len(terms)==13
    names = []
    for (codec, _), row in zip(phrases,terms):
        assert len(row)==9 and max(len(t.encode(codec)) for t in row[:4]) + 6 < 24
        assert max(len((row[4]+' '+t).encode(codec)) for t in row[5:]) + 3 < 24
        names.append(','.join(quote(t,codec,0) for t in row))
    assert len(accept) == len(navigation) == len(phrases)
    verbs = [','.join(quote(t, codec, 0) for t in actions)
             for (codec, _), actions in zip(phrases, accept)]
    menu = [','.join(quote(t, codec, 0) for t in actions)
            for (codec, _), actions in zip(phrases, navigation)]
    assert len(gestures) == len(phrases)
    guides = []
    for (codec, _), row in zip(phrases, gestures):
        assert len(row)==4 and max(len(t.encode(codec)) for t in row[:2]) <= 16
        guides.append(','.join(quote(t, codec, int(i>=2)) for i,t in enumerate(row)))
    data = ""
    for name, count, rows in (("instructions",4,lines), ("names",9,names), ("verbs",2,verbs),
                              ("navigation",2,menu), ("gestures",4,guides)):
        data += f"static constexpr const char* {name}[13][{count}]={{\n"
        data += ",\n".join(" {" + row + "}" for row in rows) + "\n};\n"
    Path(path).write_text(data, encoding="ascii", newline="\n")
