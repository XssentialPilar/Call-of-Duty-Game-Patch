"""Generate controller instructions in the original cl_language code pages.

Keep the formatting owned by the caller. keyHintPrint supplies a single key,
including in the two Bastogne hints whose stock strings omit the placeholder.
The cgame HUD searches for literal [%s] before formatting the item name.
Only brace tokens are expanded by the controller text adapter.
"""
from pathlib import Path
import re

from pad_strings import phrases


# Translation order follows pad_strings.phrases. Both English slots use en.
# UO has a second copy of each of these SCRIPT_* resources.
_messages = []
_keys = {}
_token = re.compile(r"\{(?:LOOK|MOVE|PREV|NEXT|CYCLE|USE|FIRE|TOGGLE)\}")


def _add(keys, en, fr, de, it, es, ru, pl, ko, tw, ja, cn, th):
    index = len(_messages)
    row = (en, fr, de, it, es, en, ru, pl, ko, tw, ja, cn, th)
    if keys == "SCRIPT_HINT_CROUCHTOGGLEFROM":
        row = tuple(t.replace("%s", "{TOGGLE}%s") for t in row)
    _messages.append(row)
    for name in keys.split():
        # The stance HUD searches for the same bracketed placeholder
        # as the pickup HUD. Its paired training message also accepts it.
        if name.startswith("CGAME_STANCEHINT_"):
            _messages[index] = tuple(t.replace("%s", "[%s]") for t in _messages[index])
        for key in ((name, "GMI_" + name) if name.startswith("SCRIPT_") else (name,)):
            if key in _keys:
                raise ValueError(f"Duplicate tutorial key {key}")
            _keys[key] = index


_add("TRAINING_FIVESIGNS",
     "Use {LOOK} to look at all five large signs.",
     "Regardez les cinq grands panneaux avec {LOOK}.",
     "Sieh dir mit {LOOK} die fünf großen Schilder an.",
     "Usa {LOOK} per guardare i cinque cartelli grandi.",
     "Mira los cinco carteles grandes con {LOOK}.",
     "Осмотрите все пять больших знаков с помощью {LOOK}.",
     "Użyj {LOOK}, aby spojrzeć na pięć dużych tablic.",
     "{LOOK}로 큰 표지판 다섯 개를 모두 보십시오.",
     "用 {LOOK} 查看五個大型告示牌。",
     "{LOOK} で大きな看板を5つとも見ろ。",
     "用 {LOOK} 查看五块大告示牌。",
     "ใช้ {LOOK} มองป้ายใหญ่ทั้งห้าป้าย")

_add("TRAINING_CLIMBLADDER",
     "Move toward the ladder with {MOVE} and look up with {LOOK} to climb.",
     "Avancez vers l'échelle avec {MOVE} et regardez en haut avec {LOOK}.",
     "Geh mit {MOVE} zur Leiter und sieh mit {LOOK} nach oben.",
     "Avanza verso la scala con {MOVE} e guarda in alto con {LOOK}.",
     "Avanza hacia la escalera con {MOVE} y mira arriba con {LOOK}.",
     "Подойдите к лестнице с помощью {MOVE} и посмотрите вверх с помощью {LOOK}.",
     "Podejdź do drabiny za pomocą {MOVE} i spójrz w górę za pomocą {LOOK}.",
     "{MOVE}로 사다리에 다가가 {LOOK}로 위를 보십시오.",
     "用 {MOVE} 走向梯子，再用 {LOOK} 往上看即可攀爬。",
     "{MOVE} ではしごに近づき、{LOOK} で上を向いて登れ。",
     "用 {MOVE} 走向梯子，再用 {LOOK} 向上看即可攀爬。",
     "ใช้ {MOVE} เดินเข้าหาบันได แล้วใช้ {LOOK} มองขึ้นเพื่อปีน")

# training.gsc and pathfinder.gsc call keyHintPrint with the +scores
# binding. The first hint refers to the list, the second to its active item.
_add("SCRIPT_HINT_OBJECTIVEKEY",
     "Press %s to view your objectives.",
     "Appuyez sur %s pour voir vos objectifs.",
     "Drücke %s, um deine Ziele anzusehen.",
     "Premi %s per vedere gli obiettivi.",
     "Pulsa %s para ver tus objetivos.",
     "Нажмите %s, чтобы посмотреть задачи.",
     "Naciśnij %s, aby zobaczyć cele.",
     "%s 버튼을 눌러 목표를 확인하십시오.",
     "按 %s 查看任務目標。",
     "%s を押して目標を確認しろ。",
     "按 %s 查看任务目标。",
     "กด %s เพื่อดูเป้าหมายทั้งหมด")

_add("SCRIPT_HINT_CHECKCURRENTOBJECTIVE",
     "Press %s to check your current objective.",
     "Appuyez sur %s pour voir votre objectif actuel.",
     "Drücke %s, um dein aktuelles Ziel zu sehen.",
     "Premi %s per vedere l'obiettivo attuale.",
     "Pulsa %s para ver tu objetivo actual.",
     "Нажмите %s, чтобы узнать текущую задачу.",
     "Naciśnij %s, aby sprawdzić bieżący cel.",
     "%s 버튼을 눌러 현재 목표를 확인하십시오.",
     "按 %s 查看目前的目標。",
     "%s を押して現在の目標を確認しろ。",
     "按 %s 查看当前目标。",
     "กด %s เพื่อดูเป้าหมายปัจจุบัน")

_add("SCRIPT_HINT_STRAFELEFT",
     "Tilt %s to the left.",
     "Inclinez %s vers la gauche.",
     "Bewege %s nach links.",
     "Inclina %s a sinistra.",
     "Inclina %s hacia la izquierda.",
     "Отклоните %s влево.",
     "Wychyl %s w lewo.",
     "%s을 왼쪽으로 기울이십시오.",
     "將 %s 往左推。",
     "%s を左に倒せ。",
     "将 %s 向左推。",
     "เอียง %s ไปทางซ้าย")

_add("SCRIPT_HINT_STRAFERIGHT",
     "Tilt %s to the right.",
     "Inclinez %s vers la droite.",
     "Bewege %s nach rechts.",
     "Inclina %s a destra.",
     "Inclina %s hacia la derecha.",
     "Отклоните %s вправо.",
     "Wychyl %s w prawo.",
     "%s을 오른쪽으로 기울이십시오.",
     "將 %s 往右推。",
     "%s を右に倒せ。",
     "将 %s 向右推。",
     "เอียง %s ไปทางขวา")

_add("SCRIPT_HINT_MOVEFORWARD",
     "Push %s up to move forward.",
     "Poussez %s vers le haut pour avancer.",
     "Drücke %s nach oben, um vorwärts zu gehen.",
     "Spingi %s in alto per avanzare.",
     "Mueve %s hacia arriba para avanzar.",
     "Отклоните %s вверх, чтобы идти вперёд.",
     "Wychyl %s w górę, aby ruszyć do przodu.",
     "%s을 위로 밀어 전진하십시오.",
     "將 %s 往上推即可前進。",
     "%s を上に倒して前進しろ。",
     "将 %s 向上推即可前进。",
     "ดัน %s ขึ้นเพื่อเดินหน้า")

_add("SCRIPT_HINT_MOVEBACKWARD",
     "Pull %s down to move backward.",
     "Tirez %s vers le bas pour reculer.",
     "Ziehe %s nach unten, um rückwärts zu gehen.",
     "Tira %s in basso per arretrare.",
     "Mueve %s hacia abajo para retroceder.",
     "Отклоните %s вниз, чтобы идти назад.",
     "Wychyl %s w dół, aby się cofnąć.",
     "%s을 아래로 당겨 후진하십시오.",
     "將 %s 往下拉即可後退。",
     "%s を下に倒して後退しろ。",
     "将 %s 向下拉即可后退。",
     "ดึง %s ลงเพื่อถอยหลัง")

_add("SCRIPT_HINT_STANDKEY CGAME_STANCEHINT_STAND",
     "Press %s to stand up.",
     "Appuyez sur %s pour vous relever.",
     "Drücke %s, um aufzustehen.",
     "Premi %s per alzarti.",
     "Pulsa %s para levantarte.",
     "Нажмите %s, чтобы встать.",
     "Naciśnij %s, aby wstać.",
     "%s 버튼을 눌러 일어서십시오.",
     "按 %s 站起來。",
     "%s を押して立ち上がれ。",
     "按 %s 站起来。",
     "กด %s เพื่อยืนขึ้น")

_add("CGAME_STANCEHINT_JUMP",
     "Press %s to jump.",
     "Appuyez sur %s pour sauter.",
     "Drücke %s, um zu springen.",
     "Premi %s per saltare.",
     "Pulsa %s para saltar.",
     "Нажмите %s, чтобы прыгнуть.",
     "Naciśnij %s, aby skoczyć.",
     "%s 버튼을 눌러 점프하십시오.",
     "按 %s 跳躍。",
     "%s を押してジャンプしろ。",
     "按 %s 跳跃。",
     "กด %s เพื่อกระโดด")

_add("SCRIPT_HINT_CROUCHKEY CGAME_STANCEHINT_CROUCH",
     "Tap %s to crouch.",
     "Appuyez brièvement sur %s pour vous accroupir.",
     "Drücke kurz %s, um dich zu ducken.",
     "Premi brevemente %s per accovacciarti.",
     "Pulsa %s para agacharte.",
     "Коротко нажмите %s, чтобы присесть.",
     "Naciśnij krótko %s, aby kucnąć.",
     "%s 버튼을 짧게 눌러 웅크리십시오.",
     "輕按 %s 蹲下。",
     "%s を短く押してしゃがめ。",
     "轻按 %s 蹲下。",
     "แตะ %s เพื่อย่อตัว")

_add("SCRIPT_HINT_CROUCHTOGGLEFROM",
     "Press %s again to stand up.", "Appuyez de nouveau sur %s pour vous relever.",
     "Drücke erneut %s zum Aufstehen.", "Premi di nuovo %s per alzarti.",
     "Pulsa %s otra vez para levantarte.", "Снова нажмите %s, чтобы встать.",
     "Naciśnij %s ponownie, aby wstać.", "다시 %s 버튼을 누르면 일어섭니다.",
     "再按一次 %s 站起來。", "もう一度 %s で立ち上がれ。",
     "再按一次 %s 站起来。", "กด %s อีกครั้งเพื่อยืนขึ้น")

_add("SCRIPT_HINT_JUMPSTANDKEY",
     "While standing, press %s to jump.", "Debout, appuyez sur %s pour sauter.",
     "Drücke im Stehen %s zum Springen.", "In piedi, premi %s per saltare.",
     "De pie, pulsa %s para saltar.", "Стоя нажмите %s, чтобы прыгнуть.",
     "Stojąc, naciśnij %s, aby skoczyć.", "서 있을 때 %s 버튼을 누르면 점프합니다.",
     "站立時按 %s 跳躍。", "立った状態で %s を押してジャンプしろ。",
     "站立时按 %s 跳跃。", "ขณะยืน ให้กด %s เพื่อกระโดด")

_add("SCRIPT_HINT_PRONEKEY SCRIPT_HINT_HOLDDOWNPRONEKEY CGAME_STANCEHINT_PRONE",
     "Hold %s to go prone.",
     "Maintenez %s pour vous allonger.",
     "Halte %s gedrückt, um dich hinzulegen.",
     "Tieni premuto %s per sdraiarti.",
     "Mantén %s para tumbarte.",
     "Удерживайте %s, чтобы лечь.",
     "Przytrzymaj %s, aby się położyć.",
     "%s 버튼을 길게 눌러 엎드리십시오.",
     "按住 %s 趴下。",
     "%s を長押しして伏せろ。",
     "按住 %s 趴下。",
     "กด %s ค้างไว้เพื่อหมอบ")

_add("SCRIPT_HINT_HOLDDOWNADSKEY",
     "Hold %s to aim down the sights.",
     "Maintenez %s pour viser.",
     "Halte %s gedrückt, um zu zielen.",
     "Tieni premuto %s per mirare.",
     "Mantén %s para apuntar.",
     "Удерживайте %s, чтобы прицелиться.",
     "Przytrzymaj %s, aby celować przez przyrządy.",
     "%s 버튼을 길게 눌러 조준하십시오.",
     "按住 %s 使用瞄具瞄準。",
     "%s を押し続けて照準を合わせろ。",
     "按住 %s 使用瞄具瞄准。",
     "กด %s ค้างไว้เพื่อเล็งผ่านศูนย์เล็ง")

_add("SCRIPT_HINT_MELEEATTACK",
     "Press %s for a melee attack.",
     "Appuyez sur %s pour frapper au corps à corps.",
     "Drücke %s für einen Nahkampfangriff.",
     "Premi %s per attaccare in mischia.",
     "Pulsa %s para atacar cuerpo a cuerpo.",
     "Нажмите %s, чтобы ударить в ближнем бою.",
     "Naciśnij %s, aby zaatakować wręcz.",
     "%s 버튼을 눌러 근접 공격을 하십시오.",
     "按 %s 發動近戰攻擊。",
     "%s を押して格闘攻撃を繰り出せ。",
     "按 %s 发动近战攻击。",
     "กด %s เพื่อโจมตีระยะประชิด")

_add("DAWNVILLE_RATE_OF_FIRE",
     "Press %s to change fire mode.",
     "Appuyez sur %s pour changer de mode de tir.",
     "Drücke %s, um den Feuermodus zu wechseln.",
     "Premi %s per cambiare modalità di fuoco.",
     "Pulsa %s para cambiar el modo de disparo.",
     "Нажмите %s, чтобы сменить режим огня.",
     "Naciśnij %s, aby zmienić tryb ognia.",
     "%s 버튼을 눌러 사격 모드를 바꾸십시오.",
     "按 %s 切換射擊模式。",
     "%s を押して射撃モードを切り替えろ。",
     "按 %s 切换射击模式。",
     "กด %s เพื่อเปลี่ยนโหมดยิง")

_add("SCRIPT_HINT_RELOAD",
     "Tap %s to reload.",
     "Appuyez brièvement sur %s pour recharger.",
     "Drücke kurz %s, um nachzuladen.",
     "Premi brevemente %s per ricaricare.",
     "Pulsa %s para recargar.",
     "Коротко нажмите %s, чтобы перезарядить оружие.",
     "Naciśnij krótko %s, aby przeładować.",
     "%s 버튼을 짧게 눌러 재장전하십시오.",
     "輕按 %s 重新裝填。",
     "%s を短く押してリロードしろ。",
     "轻按 %s 重新装弹。",
     "แตะ %s เพื่อบรรจุกระสุนใหม่")

# Training prints these two instructions consecutively. Keep direct slot
# bindings as %s so the active layout can supply the correct chord.
_add("SCRIPT_HINT_FIRSTWEAPONKEY",
     "First weapon %s. Browse with {PREV} / {NEXT}.",
     "Première arme avec %s. Parcourez l'inventaire avec {PREV} et {NEXT}.",
     "Erste Waffe mit %s. Mit {PREV} und {NEXT} durch das Inventar blättern.",
     "Premi %s per la prima arma. Scorri l'inventario con {PREV} e {NEXT}.",
     "Primera arma %s. Inventario {PREV} / {NEXT}.",
     "Нажмите %s для выбора первого оружия. Листайте снаряжение с помощью {PREV} и {NEXT}.",
     "Naciśnij %s, aby wybrać pierwszą broń. Przeglądaj ekwipunek za pomocą {PREV} i {NEXT}.",
     "%s 버튼으로 첫 번째 무기를 선택하고 {PREV} 및 {NEXT} 버튼으로 장비를 전환하십시오.",
     "按 %s 選擇第一把武器。用 {PREV} 和 {NEXT} 瀏覽裝備。",
     "%s で1つ目の武器を選び、{PREV} と {NEXT} で装備を切り替えろ。",
     "按 %s 选择第一把武器。用 {PREV} 和 {NEXT} 浏览装备。",
     "กด %s เพื่อเลือกอาวุธแรก ใช้ {PREV} และ {NEXT} เพื่อเลื่อนดูอุปกรณ์")

_add("SCRIPT_HINT_SECONDWEAPONKEY SCRIPT_HINT_SWITCHTOSECONDWEAPON",
     "Second weapon %s. Cycle weapons with {CYCLE}.",
     "Seconde arme avec %s. Faites défiler les armes et les grenades avec {CYCLE}.",
     "Zweite Waffe mit %s. Mit {CYCLE} durch Waffen und Granaten schalten.",
     "Premi %s per la seconda arma. Scorri armi e granate con {CYCLE}.",
     "Segunda arma %s. Cambia de arma con {CYCLE}.",
     "Нажмите %s для выбора второго оружия. Переключайте оружие и гранаты с помощью {CYCLE}.",
     "Naciśnij %s, aby wybrać drugą broń. Zmieniaj broń i granaty za pomocą {CYCLE}.",
     "%s 버튼으로 두 번째 무기를 선택하고 {CYCLE} 버튼으로 무기와 수류탄을 전환하십시오.",
     "按 %s 選擇第二把武器。按 {CYCLE} 輪流切換武器和手榴彈。",
     "%s で2つ目の武器を選び、{CYCLE} で武器と手榴弾を切り替えろ。",
     "按 %s 选择第二把武器。按 {CYCLE} 依次切换武器和手榴弹。",
     "กด %s เพื่อเลือกอาวุธที่สอง กด {CYCLE} เพื่อสลับอาวุธและระเบิดมือ")

_add("TRAINING_OBJ7B",
     "Switch weapons with {PREV}, {NEXT} or {CYCLE}. Hit the target 3 more times.",
     "Changez d'arme avec {PREV}, {NEXT} ou {CYCLE}. Encore 3 tirs au but.",
     "Waffe mit {PREV}, {NEXT} oder {CYCLE} wechseln. Noch 3 Treffer.",
     "Cambia arma con {PREV}, {NEXT} o {CYCLE}. Altri 3 colpi a segno.",
     "Cambia de arma con {PREV}, {NEXT} o {CYCLE}. Acierta 3 veces más.",
     "Смените оружие с помощью {PREV}, {NEXT} или {CYCLE}. Ещё 3 попадания.",
     "Zmień broń za pomocą {PREV}, {NEXT} lub {CYCLE}. Traf jeszcze 3 razy.",
     "{PREV}, {NEXT}, {CYCLE} 중 하나로 무기를 바꾸고 표적을 3번 더 맞히십시오.",
     "用 {PREV}、{NEXT} 或 {CYCLE} 切換武器，再擊中目標 3 次。",
     "{PREV}、{NEXT}、{CYCLE} で武器を替え、さらに3回的に当てろ。",
     "用 {PREV}、{NEXT} 或 {CYCLE} 切换武器，再击中目标 3 次。",
     "เปลี่ยนอาวุธด้วย {PREV}, {NEXT} หรือ {CYCLE} แล้วยิงให้โดนเป้าอีก 3 ครั้ง")

_add("TRAINING_OBJ10",
     "Go through the last gate to finish training.",
     "Passez le dernier portail pour terminer l'entraînement.",
     "Geh durch das letzte Tor, um die Ausbildung abzuschließen.",
     "Attraversa l'ultimo cancello per completare l'addestramento.",
     "Cruza la última puerta para terminar el entrenamiento.",
     "Пройдите через последние ворота, чтобы завершить обучение.",
     "Przejdź przez ostatnią bramę, aby ukończyć szkolenie.",
     "마지막 문을 통과해 훈련을 마치십시오.",
     "穿過最後一道門，完成訓練。",
     "最後の門を通って訓練を終えろ。",
     "穿过最后一道门，完成训练。",
     "ผ่านประตูสุดท้ายเพื่อจบการฝึก")

_add("SCRIPT_HINT_TRAINING_SWITCHTOGRENADE SCRIPT_HINT_SWITCHTOGRENADE",
     "Select grenades with %s or cycle to them with {PREV} / {NEXT}. Throw with {FIRE}.",
     "Sélectionnez les grenades avec %s ou faites défiler avec {PREV} / {NEXT}. Lancez avec {FIRE}.",
     "Granaten mit %s wählen oder mit {PREV} / {NEXT} durchschalten. Mit {FIRE} werfen.",
     "Scegli le granate con %s o scorri con {PREV} / {NEXT}. Lancia con {FIRE}.",
     "Busca las granadas con {PREV} / {NEXT} o usa %s. Lánzalas con {FIRE}.",
     "Выберите гранаты с помощью %s или найдите их кнопкой {PREV} / {NEXT}. Для броска нажмите {FIRE}.",
     "Wybierz granaty za pomocą %s lub przełącz na nie za pomocą {PREV} / {NEXT}. Rzuć za pomocą {FIRE}.",
     "%s 또는 {PREV} / {NEXT} 버튼으로 수류탄을 선택하고 {FIRE} 버튼으로 던지십시오.",
     "按 %s 選擇手榴彈，或用 {PREV} / {NEXT} 切換至手榴彈。按 {FIRE} 投擲。",
     "%s または {PREV} / {NEXT} で手榴弾を選び、{FIRE} で投げろ。",
     "按 %s 选择手榴弹，或用 {PREV} / {NEXT} 切换至手榴弹。按 {FIRE} 投掷。",
     "เลือกระเบิดมือด้วย %s หรือเลื่อนหาด้วย {PREV} / {NEXT} แล้วกด {FIRE} เพื่อขว้าง")

_add("TRAINING_GRENADEDOORWINDOW",
     "Use {FIRE} to throw a grenade through the doorway and each window.",
     "Avec {FIRE}, lancez une grenade par la porte et par chaque fenêtre.",
     "Wirf mit {FIRE} je eine Granate durch die Tür und jedes Fenster.",
     "Usa {FIRE} per lanciare una granata attraverso la porta e ogni finestra.",
     "Usa {FIRE} para lanzar una granada por la puerta y por cada ventana.",
     "Нажимайте {FIRE}, чтобы бросить по гранате в дверь и в каждое окно.",
     "Użyj {FIRE}, aby wrzucić po granacie przez drzwi i każde okno.",
     "{FIRE} 버튼으로 출입구와 각 창문에 수류탄을 하나씩 던지십시오.",
     "用 {FIRE} 往門口和每扇窗戶各投一枚手榴彈。",
     "{FIRE} でドアと各窓から手榴弾を1個ずつ投げ込め。",
     "用 {FIRE} 往门口和每扇窗户各扔一枚手榴弹。",
     "กด {FIRE} ขว้างระเบิดมือผ่านประตูและหน้าต่างทุกบานอย่างละลูก")

_add("PATHFINDER_GRENADEHINT",
     "Select grenades with %s and throw with {FIRE} to clear rooms.",
     "Choisissez les grenades avec %s et lancez-les avec {FIRE} pour nettoyer les pièces.",
     "Wähle Granaten mit %s und wirf sie mit {FIRE}, um Räume zu räumen.",
     "Seleziona le granate con %s e lanciale con {FIRE} per liberare le stanze.",
     "Despeja las salas con granadas. Elige con %s y lanza con {FIRE}.",
     "Для зачистки комнат выберите гранаты кнопкой %s и бросайте их кнопкой {FIRE}.",
     "Wybierz granaty za pomocą %s i rzucaj je za pomocą {FIRE}, aby oczyścić pomieszczenia.",
     "%s 버튼으로 수류탄을 선택하고 {FIRE} 버튼으로 던져 방 안의 적을 소탕하십시오.",
     "按 %s 選擇手榴彈，按 {FIRE} 投擲，清除房間裡的敵人。",
     "%s で手榴弾を選び、{FIRE} で投げて室内の敵を一掃しろ。",
     "按 %s 选择手榴弹，按 {FIRE} 投掷，清除房间里的敌人。",
     "เลือกระเบิดมือด้วย %s แล้วกด {FIRE} ขว้างเพื่อกวาดล้างศัตรูในห้อง")

_add("PATHFINDER_OBJECTIVEHINT",
     "Press %s to see your next objective.",
     "Appuyez sur %s pour voir votre prochain objectif.",
     "Drücke %s für dein nächstes Ziel.",
     "Premi %s per vedere il prossimo obiettivo.",
     "Pulsa %s para ver tu próximo objetivo.",
     "Нажмите %s, чтобы увидеть следующую задачу.",
     "Naciśnij %s, aby zobaczyć następny cel.",
     "%s 버튼을 눌러 다음 목표를 확인하십시오.",
     "按 %s 查看下一個目標。",
     "%s を押して次の目標を確認しろ。",
     "按 %s 查看下一个目标。",
     "กด %s เพื่อดูเป้าหมายถัดไป")

_add("TRAINING_PICKUP_CARBINE",
     "Hold {USE} to pick up the second M1A1 Carbine.",
     "Maintenez {USE} pour ramasser la seconde carabine M1A1.",
     "Halte {USE} gedrückt, um den zweiten M1A1-Karabiner aufzuheben.",
     "Tieni premuto {USE} per raccogliere la seconda carabina M1A1.",
     "Mantén {USE} para recoger la segunda carabina M1A1.",
     "Удерживайте {USE}, чтобы подобрать второй карабин M1A1.",
     "Przytrzymaj {USE}, aby podnieść drugi karabinek M1A1.",
     "{USE} 버튼을 길게 눌러 두 번째 M1A1 카빈을 집으십시오.",
     "按住 {USE} 拾取第二把 M1A1 卡賓槍。",
     "{USE} を長押しして2丁目のM1A1カービンを拾え。",
     "按住 {USE} 拾取第二把 M1A1 卡宾枪。",
     "กด {USE} ค้างไว้เพื่อเก็บปืนคาร์บิน M1A1 กระบอกที่สอง")

_add("SCRIPT_HINT_PICKUPWEAPONKEY",
     "Look at a weapon and hold %s to pick it up.",
     "Regardez une arme et maintenez %s pour la ramasser.",
     "Schau die Waffe an und halte %s gedrückt, um sie aufzuheben.",
     "Guarda un'arma e tieni premuto %s per raccoglierla.",
     "Mira el arma y mantén %s para recogerla.",
     "Посмотрите на оружие и удерживайте %s, чтобы подобрать его.",
     "Spójrz na broń i przytrzymaj %s, aby ją podnieść.",
     "무기를 바라보고 %s 버튼을 길게 눌러 집으십시오.",
     "看著武器並按住 %s 即可拾取。",
     "武器に視線を合わせて %s を長押しすると拾える。",
     "看向武器并按住 %s 即可拾取。",
     "มองไปที่อาวุธแล้วกด %s ค้างไว้เพื่อเก็บ")

_add("SCRIPT_HINT_SWAPWEAPONSKEY",
     "Look at another weapon and hold %s to swap.",
     "Regardez une autre arme et maintenez %s pour l'échanger.",
     "Schau eine andere Waffe an und halte %s gedrückt, um sie zu tauschen.",
     "Guarda un'altra arma e tieni premuto %s per scambiarla.",
     "Mantén %s para cambiar el arma por la que miras.",
     "Посмотрите на другое оружие и удерживайте %s для обмена.",
     "Spójrz na inną broń i przytrzymaj %s, aby ją wymienić.",
     "다른 무기를 바라보고 %s 버튼을 길게 눌러 교체하십시오.",
     "看著另一把武器並按住 %s 即可交換。",
     "別の武器に視線を合わせて %s を長押しすると交換できる。",
     "看向另一把武器并按住 %s 即可交换。",
     "มองไปที่อาวุธอื่นแล้วกด %s ค้างไว้เพื่อแลกอาวุธ")

_add("SCRIPT_HINT_PICKUPAMMOKEY",
     "For ammo, approach a weapon or look at it and hold %s.",
     "Pour les munitions, approchez-vous de l'arme ou visez-la et maintenez %s.",
     "Für Munition zur Waffe gehen oder sie ansehen und %s gedrückt halten.",
     "Per le munizioni, avvicinati all'arma o guardala e tieni premuto %s.",
     "Acércate o mantén %s para recoger munición.",
     "Для сбора патронов подойдите к оружию или наведитесь на него и удерживайте %s.",
     "Aby zebrać amunicję, podejdź do broni lub spójrz na nią i przytrzymaj %s.",
     "탄약을 얻으려면 무기에 다가가거나 무기를 보고 %s 버튼을 길게 누르십시오.",
     "走近武器，或看著它並按住 %s 拾取彈藥。",
     "武器に近づくか、視線を合わせて %s を長押しして弾薬を拾え。",
     "走近武器，或看向它并按住 %s 拾取弹药。",
     "เก็บกระสุนโดยเข้าใกล้อาวุธ หรือมองที่อาวุธแล้วกด %s ค้างไว้")

_add("SCRIPT_HINT_USECINDERBLOCKWALL",
     "Approach the block wall and hold %s to plant the explosives.",
     "Approchez-vous du mur de parpaings et maintenez %s pour poser les explosifs.",
     "Geh zur Betonmauer und halte %s gedrückt, um den Sprengstoff anzubringen.",
     "Raggiungi il muro di cemento e tieni premuto %s per piazzare gli esplosivi.",
     "Acércate al muro de bloques y mantén %s para colocar los explosivos.",
     "Подойдите к бетонной стене и удерживайте %s, чтобы заложить взрывчатку.",
     "Podejdź do betonowej ściany i przytrzymaj %s, aby podłożyć ładunki.",
     "블록 벽에 다가가 %s 버튼을 길게 눌러 폭약을 설치하십시오.",
     "靠近水泥磚牆並按住 %s 安置炸藥。",
     "ブロック塀に近づき、%s を長押しして爆薬を仕掛けろ。",
     "靠近水泥砖墙并按住 %s 安放炸药。",
     "เข้าใกล้กำแพงบล็อกแล้วกด %s ค้างไว้เพื่อวางระเบิด")

# tankdrivecountry.gsc prints the movement line directly, then passes
# +gostand to keyHintPrint for hull alignment.
_add("TANKDRIVECOUNTRY_PRESSMOVEME",
     "Use {MOVE} to move and turn the tank.",
     "Utilisez {MOVE} pour déplacer et faire tourner le char.",
     "Mit {MOVE} kannst du den Panzer fahren und drehen.",
     "Usa {MOVE} per muovere e girare il carro armato.",
     "Usa {MOVE} para mover y girar el tanque.",
     "Управляйте движением и поворотом танка с помощью {MOVE}.",
     "Użyj {MOVE}, aby jechać i skręcać czołgiem.",
     "{MOVE}로 전차를 움직이고 방향을 바꾸십시오.",
     "用 {MOVE} 操控戰車移動和轉向。",
     "{MOVE} で戦車を移動、旋回させろ。",
     "用 {MOVE} 控制坦克移动和转向。",
     "ใช้ {MOVE} เพื่อขับและเลี้ยวรถถัง")

_add("TANKDRIVECOUNTRY_PRESSTHEJUMPBUTTON",
     "Hold %s to line up the hull with the turret.",
     "Maintenez %s pour aligner la caisse sur la tourelle.",
     "Halte %s gedrückt, um die Wanne am Turm auszurichten.",
     "Tieni premuto %s per allineare lo scafo alla torretta.",
     "Mantén %s para alinear el casco con la torreta.",
     "Удерживайте %s, чтобы развернуть корпус по направлению башни.",
     "Przytrzymaj %s, aby obrócić kadłub w kierunku wieży.",
     "%s 버튼을 길게 눌러 차체를 포탑 방향으로 돌리십시오.",
     "按住 %s 使車身對準砲塔方向。",
     "%s を押し続けて車体の向きを砲塔に合わせろ。",
     "按住 %s 使车身对准炮塔方向。",
     "กด %s ค้างไว้เพื่อหันตัวรถถังให้ตรงกับป้อมปืน")

_add("GMI_SCRIPT_HINT_SPRINT",
     "Hold %s to sprint.",
     "Maintenez %s pour sprinter.",
     "Halte %s gedrückt, um zu sprinten.",
     "Tieni premuto %s per scattare.",
     "Mantén %s para correr.",
     "Удерживайте %s для быстрого бега.",
     "Przytrzymaj %s, aby biec sprintem.",
     "%s 버튼을 길게 눌러 전력 질주하십시오.",
     "按住 %s 衝刺。",
     "%s を押し続けてダッシュしろ。",
     "按住 %s 冲刺。",
     "กด %s ค้างไว้เพื่อวิ่งเร็ว")

_add("GMI_SCRIPT_HINT_BINOC_FIRE",
     "Press %s to request artillery support.",
     "Appuyez sur %s pour demander un appui d'artillerie.",
     "Drücke %s, um Artillerieunterstützung anzufordern.",
     "Premi %s per richiedere il supporto dell'artiglieria.",
     "Pulsa %s para solicitar apoyo de artillería.",
     "Нажмите %s, чтобы вызвать огонь артиллерии.",
     "Naciśnij %s, aby wezwać wsparcie artylerii.",
     "%s 버튼을 눌러 포격 지원을 요청하십시오.",
     "按 %s 呼叫砲火支援。",
     "%s を押して支援砲撃を要請しろ。",
     "按 %s 呼叫炮火支援。",
     "กด %s เพื่อขอการยิงสนับสนุนจากปืนใหญ่")

_add("GMI_SCRIPT_HINT_BINOC_USE",
     "Use your binoculars to request artillery support.",
     "Utilisez vos jumelles pour demander un appui d'artillerie.",
     "Fordere mit dem Fernglas Artillerieunterstützung an.",
     "Usa il binocolo per richiedere il supporto dell'artiglieria.",
     "Usa los prismáticos para solicitar apoyo de artillería.",
     "Вызовите огонь артиллерии с помощью бинокля.",
     "Użyj lornetki, aby wezwać wsparcie artylerii.",
     "쌍안경으로 포격 지원을 요청하십시오.",
     "用望遠鏡呼叫砲火支援。",
     "双眼鏡を使って支援砲撃を要請しろ。",
     "用望远镜呼叫炮火支援。",
     "ใช้กล้องส่องทางไกลเพื่อขอการยิงสนับสนุนจากปืนใหญ่")

# trainbridge.gsc sets a passive hint with no argument. Only the later
# GMI_SCRIPT_HINTSTR_USEDETONATOR prompt is an instruction to press Use.
_add("GMI_SCRIPT_TRAINBRIDGE_DETONATE",
     "Be ready to use the detonator on command.",
     "Préparez-vous à actionner le détonateur sur ordre.",
     "Mach dich bereit, auf Befehl den Zünder zu betätigen.",
     "Preparati a usare il detonatore al segnale.",
     "Prepárate para usar el detonador cuando te lo ordenen.",
     "Приготовьтесь по команде нажать на детонатор.",
     "Przygotuj się do użycia detonatora na rozkaz.",
     "명령에 따라 기폭 장치를 작동할 준비를 하십시오.",
     "準備在接到命令時啟動引爆器。",
     "命令が出たら起爆装置を作動できるよう備えろ。",
     "准备在接到命令时启动引爆器。",
     "เตรียมใช้เครื่องจุดระเบิดเมื่อได้รับคำสั่ง")

_add("GMI_BASTOGNE1_PICKUP_HINT",
     "Approach the .30 cal and hold %s to pick it up.",
     "Approchez-vous de la mitrailleuse de calibre .30 et maintenez %s pour la prendre.",
     "Geh zum .30-MG und halte %s gedrückt, um es aufzuheben.",
     "Avvicinati alla mitragliatrice calibro .30 e tieni premuto %s per raccoglierla.",
     "Acércate a la ametralladora del .30 y mantén %s para recogerla.",
     "Подойдите к пулемёту калибра .30 и удерживайте %s, чтобы взять его.",
     "Podejdź do karabinu kalibru .30 i przytrzymaj %s, aby go podnieść.",
     "30구경 기관총에 다가가 %s 버튼을 길게 눌러 집으십시오.",
     "靠近 .30 口徑機槍並按住 %s 拾取。",
     "30口径機関銃に近づき、%s を長押しして拾え。",
     "靠近 .30 口径机枪并按住 %s 拾取。",
     "เข้าใกล้ปืนกลขนาด .30 แล้วกด %s ค้างไว้เพื่อเก็บ")

_add("GMI_BASTOGNE1_DEPLOY_HINT",
     "Hold %s to deploy the .30 cal.",
     "Maintenez %s pour installer la mitrailleuse de calibre .30.",
     "Halte %s gedrückt, um das .30-MG aufzustellen.",
     "Tieni premuto %s per piazzare la mitragliatrice calibro .30.",
     "Mantén %s para desplegar la ametralladora del .30.",
     "Удерживайте %s, чтобы установить пулемёт калибра .30.",
     "Przytrzymaj %s, aby rozstawić karabin kalibru .30.",
     "%s 버튼을 길게 눌러 30구경 기관총을 설치하십시오.",
     "按住 %s 架設 .30 口徑機槍。",
     "%s を長押しして30口径機関銃を設置しろ。",
     "按住 %s 架设 .30 口径机枪。",
     "กด %s ค้างไว้เพื่อตั้งปืนกลขนาด .30")

# The HUD formats the swapped gun names separately after this fragment.
_add("CGAME_SWAPWEAPONS",
     "Hold [%s] to swap", "Maintenez [%s] pour échanger",
     "[%s] gedrückt halten zum Tauschen von", "Tieni premuto [%s] per scambiare",
     "Mantén [%s] para cambiar", "Удерживайте [%s], чтобы обменять",
     "Przytrzymaj [%s], aby zamienić", "[%s] 버튼을 길게 눌러 교체",
     "按住 [%s] 交換", "[%s] 長押しで交換", "按住 [%s] 交换", "กด [%s] ค้างไว้เพื่อแลก")

_add("CGAME_PICKUPNEWWEAPON",
     "Hold [%s] to pick up %s", "Maintenez [%s] pour ramasser %s",
     "[%s] gedrückt halten, um %s aufzuheben", "Tieni premuto [%s] per raccogliere %s",
     "Mantén [%s] para recoger %s", "Удерживайте [%s], чтобы подобрать %s",
     "Przytrzymaj [%s], aby podnieść %s", "[%s] 버튼을 길게 눌러 %s 획득",
     "按住 [%s] 拾取 %s", "[%s] 長押しで %s を拾う", "按住 [%s] 拾取 %s",
     "กด [%s] ค้างไว้เพื่อเก็บ %s")

_add("CGAME_PICKUPAMMO",
     "Hold [%s] to collect %s ammo", "Maintenez [%s] pour prendre des munitions de %s",
     "[%s] gedrückt halten, um Munition für %s aufzunehmen",
     "Tieni premuto [%s] per raccogliere munizioni per %s",
     "Mantén [%s] para recoger munición de %s", "Удерживайте [%s], чтобы взять патроны для %s",
     "Przytrzymaj [%s], aby zebrać amunicję do %s", "[%s] 버튼을 길게 눌러 %s 탄약 획득",
     "按住 [%s] 拾取 %s 彈藥", "[%s] 長押しで %s の弾薬を拾う", "按住 [%s] 拾取 %s 弹药",
     "กด [%s] ค้างไว้เพื่อเก็บกระสุน %s")

_add("CGAME_PICKUPHEALTH",
     "Hold [%s] to pick up health", "Maintenez [%s] pour vous soigner",
     "[%s] gedrückt halten, um Gesundheit aufzunehmen", "Tieni premuto [%s] per curarti",
     "Mantén [%s] para recoger salud", "Удерживайте [%s], чтобы пополнить здоровье",
     "Przytrzymaj [%s], aby odnowić zdrowie", "[%s] 버튼을 길게 눌러 체력 회복",
     "按住 [%s] 恢復生命值", "[%s] 長押しで体力回復", "按住 [%s] 恢复生命值",
     "กด [%s] ค้างไว้เพื่อฟื้นพลังชีวิต")


# Keep [%s] intact for prompts also passed to the HUD formatter.
def _hold(keys, en, fr, de, it, es, ru, pl, ko, tw, ja, cn, th):
    _add(keys, "Hold [%s] to " + en, "Maintenez [%s] pour " + fr,
         "[%s] gedrückt halten, um " + de, "Tieni premuto [%s] per " + it,
         "Mantén [%s] para " + es, "Удерживайте [%s], чтобы " + ru,
         "Przytrzymaj [%s], aby " + pl, "[%s] 버튼을 길게 눌러 " + ko,
         "按住 [%s] " + tw, "[%s] 長押しで" + ja, "按住 [%s] " + cn,
         "กด [%s] ค้างไว้เพื่อ" + th)


_hold("SCRIPT_HINT_LEANLEFTKEY",
      "lean left", "vous pencher à gauche", "dich nach links zu lehnen",
      "sporgerti a sinistra", "inclinarte a la izquierda", "наклониться влево",
      "wychylić się w lewo", "왼쪽으로 기울이기", "向左傾身", "左に身を乗り出す",
      "向左倾身", "เอียงตัวไปทางซ้าย")

_hold("SCRIPT_HINT_LEANRIGHTKEY",
      "lean right", "vous pencher à droite", "dich nach rechts zu lehnen",
      "sporgerti a destra", "inclinarte a la derecha", "наклониться вправо",
      "wychylić się w prawo", "오른쪽으로 기울이기", "向右傾身", "右に身を乗り出す",
      "向右倾身", "เอียงตัวไปทางขวา")

_hold("SCRIPT_HINTSTR_PICKUPGRENADES",
      "pick up the grenades", "ramasser les grenades", "die Granaten aufzuheben",
      "raccogliere le granate", "recoger las granadas", "подобрать гранаты",
      "podnieść granaty", "수류탄 획득", "拾取手榴彈", "手榴弾を拾う", "拾取手榴弹", "เก็บระเบิดมือ")

_hold("SCRIPT_HINTSTR_PLANTEXPLOSIVES SCRIPT_HINT_PLANTEXPLOSIVES",
      "plant the explosives", "poser les explosifs", "den Sprengstoff anzubringen",
      "piazzare gli esplosivi", "colocar los explosivos", "заложить взрывчатку",
      "podłożyć ładunki", "폭약 설치", "安置炸藥", "爆薬を仕掛ける", "安放炸药", "วางระเบิด")

_hold("SCRIPT_HINTSTR_PICKUPEXPLOSIVES BRECOURT_PICKUP_EXPLOSIVES",
      "pick up the explosives", "ramasser les explosifs", "den Sprengstoff aufzuheben",
      "raccogliere gli esplosivi", "recoger los explosivos", "взять взрывчатку",
      "podnieść ładunki", "폭약 획득", "拾取炸藥", "爆薬を拾う", "拾取炸药", "เก็บวัตถุระเบิด")

_hold("SCRIPT_HINTSTR_DOCUMENTS GMI_SCRIPT_HINTSTR_GET_DOCUMENTS",
      "pick up the documents", "prendre les documents", "die Dokumente zu nehmen",
      "prendere i documenti", "recoger los documentos", "взять документы",
      "zabrać dokumenty", "문서 획득", "拾取文件", "書類を拾う", "拾取文件", "เก็บเอกสาร")

_hold("SCRIPT_HINTSTR_PICKUPPATROLLOGS",
      "take the patrol log", "prendre le journal de patrouille",
      "das Patrouillenprotokoll zu nehmen", "prendere il registro di pattuglia",
      "recoger el diario de la patrulla", "взять журнал патруля",
      "zabrać dziennik patrolu", "순찰 일지 획득", "拿取巡邏日誌", "巡回記録を拾う",
      "拿取巡逻日志", "เก็บบันทึกการลาดตระเวน")

_hold("SCRIPT_HINTSTR_USEELEVATOR",
      "activate the elevator", "actionner l'ascenseur", "den Aufzug zu starten",
      "attivare l'ascensore", "activar el ascensor", "запустить лифт",
      "uruchomić windę", "엘리베이터 작동", "啟動電梯", "エレベーターを動かす",
      "启动电梯", "เปิดใช้งานลิฟต์")

_hold("SCRIPT_HINT_LEANOUTWINDOW",
      "lean out the window", "vous pencher par la fenêtre", "dich aus dem Fenster zu lehnen",
      "sporgerti dal finestrino", "asomarte por la ventana", "высунуться из окна",
      "wychylić się przez okno", "창밖으로 몸 내밀기", "探出窗外", "窓から身を乗り出す",
      "探出窗外", "ชะโงกออกนอกหน้าต่าง")

_hold("SCRIPT_HINT_FIRSTOBJECTIVE",
      "retrieve the first objective in front of you", "prendre le premier objectif devant vous",
      "das erste Ziel vor dir aufzunehmen", "recuperare il primo obiettivo di fronte a te",
      "recoger el primer objetivo que tienes delante", "взять первый предмет перед вами",
      "zabrać pierwszy przedmiot przed sobą", "앞에 있는 첫 목표물 획득", "拿取面前的第一個目標物",
      "目の前の最初の目標物を入手", "拿取面前的第一个目标物", "เก็บเป้าหมายแรกที่อยู่ตรงหน้า")

_hold("SCRIPT_HINT_USEPRIVATEMILLS",
      "get Private Mills' attention", "attirer l'attention du soldat Mills",
      "Gefreiten Mills auf dich aufmerksam zu machen", "attirare l'attenzione del soldato Mills",
      "llamar la atención del soldado Mills", "привлечь внимание рядового Миллса",
      "zwrócić uwagę szeregowego Millsa", "밀스 이병 부르기", "引起米爾斯二等兵的注意",
      "ミルズ二等兵を呼ぶ", "引起米尔斯二等兵的注意", "เรียกพลทหารมิลส์")

_hold("PATHFINDER_BEACON",
      "set up the radio beacon", "installer la radiobalise", "die Funkbake aufzustellen",
      "installare il radiofaro", "instalar la radiobaliza", "установить радиомаяк",
      "ustawić radiolatarnię", "무선 표지기 설치", "架設無線電信標", "無線標識を設置",
      "架设无线电信标", "ติดตั้งเครื่องส่งสัญญาณวิทยุ")

_hold("PATHFINDER_LEGBAG",
      "pick up the leg bag", "ramasser le sac de jambe", "die Beintasche aufzuheben",
      "raccogliere la borsa da gamba", "recoger la bolsa de pierna", "подобрать набедренную сумку",
      "podnieść torbę udową", "다리 가방 획득", "拾取腿包", "レッグバッグを拾う",
      "拾取腿包", "เก็บกระเป๋าติดขา")

_hold("CARRIDE_HINT_GETINCAR DAWNVILLE_CAR",
      "get in the car", "monter dans la voiture", "ins Auto einzusteigen",
      "salire in auto", "subir al coche", "сесть в машину", "wsiąść do samochodu",
      "자동차 탑승", "上車", "車に乗る", "上车", "ขึ้นรถ")

_hold("DAM_GET_IN_TRUCK GMI_TRENCHES_USE_TRUCK",
      "get in the truck", "monter dans le camion", "in den Lkw einzusteigen",
      "salire sul camion", "subir al camión", "сесть в грузовик", "wsiąść do ciężarówki",
      "트럭 탑승", "登上卡車", "トラックに乗る", "登上卡车", "ขึ้นรถบรรทุก")

_hold("DAWNVILLE_PANZER",
      "swap your weapon for the Panzerfaust", "échanger votre arme contre le Panzerfaust",
      "deine Waffe gegen die Panzerfaust zu tauschen", "scambiare l'arma con il Panzerfaust",
      "cambiar tu arma por el Panzerfaust", "сменить оружие на фаустпатрон",
      "zamienić broń na Panzerfaust", "판처파우스트로 무기 교체", "換上鐵拳反坦克武器",
      "パンツァーファウストに持ち替える", "换上铁拳反坦克武器", "เปลี่ยนอาวุธเป็นแพนเซอร์เฟาสท์")

_hold("DAWNVILLE_TEAMMATEMOVE",
      "ask your teammate to move", "faire bouger votre coéquipier",
      "deinen Kameraden zum Weitergehen aufzufordern", "far spostare il tuo compagno",
      "pedirle a tu compañero que se mueva", "попросить товарища отойти",
      "poprosić towarzysza o przejście", "아군에게 이동 요청", "請隊友移動",
      "味方を移動させる", "请队友移动", "ขอให้เพื่อนร่วมทีมขยับ")

_hold("CHATEAU_BUSTS",
      "turn the bust", "faire pivoter le buste", "die Büste zu drehen",
      "ruotare il busto", "girar el busto", "повернуть бюст", "obrócić popiersie",
      "흉상 돌리기", "轉動半身像", "胸像を回す", "转动半身像", "หมุนรูปปั้นครึ่งตัว")

_hold("ROCKET_FUEL_LEVER",
      "fuel the rockets", "remplir les réservoirs des fusées", "die Raketen zu betanken",
      "rifornire i razzi", "repostar los cohetes", "заправить ракеты",
      "zatankować rakiety", "로켓 연료 주입", "為火箭加注燃料", "ロケットに燃料を補給",
      "为火箭加注燃料", "เติมเชื้อเพลิงจรวด")

_hold("TANKDRIVECOUNTRY_PRESSUSETOLOOK",
      "open the hatch and look around", "ouvrir la trappe et regarder autour de vous",
      "die Luke zu öffnen und dich umzusehen", "aprire il portello e guardarti attorno",
      "abrir la escotilla y mirar alrededor", "открыть люк и осмотреться",
      "otworzyć właz i rozejrzeć się", "해치를 열고 둘러보기", "打開艙蓋環顧四周",
      "ハッチを開けて見回す", "打开舱盖环顾四周", "เปิดฝาแล้วมองไปรอบ ๆ")

_hold("GMI_SCRIPT_HINTSTR_GETINTHEBOAT",
      "get into the boat", "monter dans le bateau", "ins Boot zu steigen",
      "salire sulla barca", "subir a la lancha", "сесть в лодку", "wsiąść do łodzi",
      "보트 탑승", "上船", "ボートに乗る", "上船", "ขึ้นเรือ")

_hold("GMI_SCRIPT_HINTSTR_USEDETONATOR",
      "activate the detonator", "actionner le détonateur", "den Zünder zu betätigen",
      "attivare il detonatore", "activar el detonador", "активировать детонатор",
      "uruchomić zapalnik", "기폭 장치 작동", "啟動引爆器", "起爆装置を作動",
      "启动引爆器", "เปิดใช้เครื่องจุดระเบิด")

_hold("GMI_SCRIPT_HINTSTR_FUEL_WHEEL",
      "turn the shut-off valve", "tourner la vanne d'arrêt", "das Absperrventil zu drehen",
      "girare la valvola di chiusura", "girar la válvula de cierre", "повернуть запорный вентиль",
      "obrócić zawór odcinający", "차단 밸브 돌리기", "轉動截止閥", "遮断弁を回す",
      "转动截止阀", "หมุนวาล์วปิด")

_hold("GMI_SCRIPT_HINTSTR_GET_IN_SIDECAR",
      "get into the sidecar", "monter dans le side-car", "in den Beiwagen zu steigen",
      "salire sul sidecar", "subir al sidecar", "сесть в коляску мотоцикла",
      "wsiąść do kosza motocykla", "사이드카 탑승", "坐進邊車", "側車に乗る",
      "坐进边车", "ขึ้นรถพ่วงข้าง")

_hold("GMI_SCRIPT_USE_TO_EXIT_TURRET GMI_BOMBER_GET_OUT_OF_TURRET",
      "leave the turret", "quitter la tourelle", "den Geschützturm zu verlassen",
      "uscire dalla torretta", "salir de la torreta", "покинуть турель",
      "opuścić wieżyczkę", "포탑에서 나가기", "離開砲塔", "銃塔から出る",
      "离开炮塔", "ออกจากป้อมปืน")

_hold("GMI_SCRIPT_HINTSTR_USE_LWG",
      "use the left waist gun", "utiliser la mitrailleuse latérale gauche",
      "das linke Seiten-MG zu bedienen", "usare la mitragliatrice laterale sinistra",
      "usar la ametralladora lateral izquierda", "занять левый бортовой пулемёт",
      "użyć lewego karabinu pokładowego", "좌측 기관총 사용", "使用左側機槍",
      "左側面機銃を使う", "使用左侧机枪", "ใช้ปืนกลด้านซ้าย")

_hold("GMI_BOMBER_TURRET_HINT",
      "enter the dorsal turret", "entrer dans la tourelle dorsale",
      "in den Rückenturm zu steigen", "entrare nella torretta dorsale",
      "entrar en la torreta dorsal", "занять верхнюю турель", "wejść do górnej wieżyczki",
      "상부 포탑 탑승", "進入背部砲塔", "上部銃塔に入る", "进入背部炮塔", "เข้าป้อมปืนด้านบน")

_hold("GMI_BOMBER_USE_TG_TURRET",
      "use the tail turret", "utiliser la tourelle arrière", "den Heckturm zu bedienen",
      "usare la torretta di coda", "usar la torreta de cola", "занять хвостовую турель",
      "użyć tylnej wieżyczki", "후미 포탑 사용", "使用機尾砲塔", "尾部銃塔を使う",
      "使用机尾炮塔", "ใช้ป้อมปืนท้ายเครื่อง")

_hold("GMI_BOMBER_USE_BAY_CRANK",
      "turn the bomb bay door crank", "tourner la manivelle de la soute à bombes",
      "die Kurbel der Bombenklappe zu drehen", "girare la manovella del vano bombe",
      "girar la manivela de la compuerta de bombas", "повернуть рукоятку бомболюка",
      "obrócić korbę drzwi komory bombowej", "폭탄창 문 손잡이 돌리기", "轉動炸彈艙門搖柄",
      "爆弾倉扉のクランクを回す", "转动炸弹舱门摇柄", "หมุนข้อเหวี่ยงประตูห้องระเบิด")

_hold("GMI_CGAME_LMGMOUNTPOINT",
      "set up your weapon", "installer votre arme", "deine Waffe aufzustellen",
      "piazzare l'arma", "desplegar tu arma", "установить оружие",
      "rozstawić broń", "무기 설치", "架設武器", "武器を設置", "架设武器", "ตั้งอาวุธ")

for _key, _weapon in (
        ("CGAME_USEMG42 CGAME_USEAIONMG42", "MG42"),
        ("CGAME_USEFLAK88", "Flak 88"),
        ("CGAME_USEFLAKVIERLING", "Flakvierling"),
        ("CGAME_USEPTRS41", "PTRS-41"),
        ("GMI_CGAME_USE30CAL", ".30 cal"),
        ("GMI_CGAME_USE50CAL", ".50 cal"),
        ("GMI_CGAME_USEDP28", "DP28"),
        ("GMI_CGAME_USEMG34", "MG34"),
        ("GMI_CGAME_USESG43", "SG43")):
    _masc = _weapon == "PTRS-41"
    _hold(_key,
          "use the " + _weapon, ("utiliser le " if _masc else "utiliser la ") + _weapon,
          _weapon + " zu bedienen", ("usare il " if _masc else "usare la ") + _weapon,
          ("usar el " if _masc else "usar la ") + _weapon, "использовать " + _weapon,
          "użyć " + _weapon, _weapon + " 사용", "使用 " + _weapon, _weapon + " を使う",
          "使用 " + _weapon, "ใช้ " + _weapon)

for _suffix, _n in (("", 2), ("1", 1)):
    _hold("GMI_SICILY2_PRESS_S_TO_GRAB_BIKE" + _suffix,
          f"take a medkit from the bike ({_n} left)",
          f"prendre une trousse sur la moto ({'reste 1' if _n == 1 else 'restent 2'})",
          f"ein Medi-Kit vom Motorrad zu nehmen (noch {_n})",
          f"prendere un kit medico dalla moto ({'rimasto 1' if _n == 1 else 'rimasti 2'})",
          f"coger un botiquín de la moto ({'queda 1' if _n == 1 else 'quedan 2'})",
          f"взять аптечку с мотоцикла (осталось {_n})",
          f"wziąć apteczkę z motocykla (pozostało {_n})",
          f"오토바이에서 구급약 획득 (남은 수량 {_n})", f"從機車拿取醫療包（剩餘 {_n} 個）",
          f"バイクから救急キットを取る（残り{_n}個）", f"从摩托车上拿取医疗包（剩余 {_n} 个）",
          f"เก็บชุดพยาบาลจากรถจักรยานยนต์ (เหลือ {_n} ชุด)")


_NO_ARGUMENT = {
    "TRAINING_FIVESIGNS", "TRAINING_CLIMBLADDER", "TRAINING_OBJ7B",
    "TRAINING_GRENADEDOORWINDOW", "TRAINING_PICKUP_CARBINE", "TRAINING_OBJ10",
    "TANKDRIVECOUNTRY_PRESSMOVEME", "GMI_SCRIPT_HINT_BINOC_USE",
    "GMI_SCRIPT_TRAINBRIDGE_DETONATE",
}
# For these short Spanish instructions the gesture, as well as the icon,
# can change while the message is on screen. The first entry also covers
# a cached hold-to-aim row when the mouse is configured as a toggle.
_SPANISH_CUES = {
    "PRONEKEY": "Pulsa [%s] para tumbarte.",
    "HOLDDOWNPRONEKEY": "Mantén [%s] para tumbarte.",
    "CROUCHKEY": "Pulsa [%s] para agacharte.",
    "STANDKEY": "Pulsa [%s] para levantarte.",
    "JUMPSTANDKEY": "De pie, pulsa [%s] para saltar.",
    "ADSKEY": "Pulsa [%s] para apuntar.",
    "HOLDDOWNADSKEY": "Mantén [%s] para apuntar.",
    "ADSSTOP": "Pulsa [%s] de nuevo para dejar de apuntar.",
    "PICKUPAMMOKEY": "Acércate o pulsa [%s] para recoger munición.",
    "PICKUPWEAPONKEY": "Mira el arma y pulsa [%s] para recogerla.",
    "SWAPWEAPONSKEY": "Pulsa [%s] para cambiar el arma por la que miras.",
}

_NAMES = re.compile(r"^[A-Z0-9_]+$")
_CPP = """// Generated by pad_tutorial.py. Requires prompt_formats.hpp.
#pragma once
namespace pad_tutorial {
static constexpr unsigned dynamicCount = @DYNAMIC@;
static constexpr unsigned count = @COUNT@;
static constexpr const char* lines[count][13] = {
@LINES@
};
struct GestureCue { const char *key, *desktop, *button; int action; bool toggle; };
static constexpr GestureCue spanishCues[] = {
@CUES@
};
struct Entry { const char* key; unsigned char index; };
static constexpr Entry entries[] = {
@KEYS@
};
static inline const char* lookup(int lang, const char* key, unsigned* slot=nullptr) {
    if (!key || unsigned(lang) >= 13) return nullptr;
    if (*key == '@') ++key;
    unsigned lo = 0, hi = sizeof(entries) / sizeof(entries[0]);
    while (lo < hi) {
        const unsigned mid = (lo + hi) / 2;
        const Entry& item = entries[mid];
        const char *a = key, *b = item.key;
        while (*b && prompt_formats::upper(*a) == *b) { ++a; ++b; }
        const int diff = int(prompt_formats::upper(*a)) - int(*b);
        if (diff < 0) hi = mid;
        else if (diff > 0) lo = mid + 1;
        else {
            if (slot) *slot = item.index;
            return lines[item.index][lang];
        }
    }
    return nullptr;
}
} // namespace pad_tutorial
"""


def _quote(text, codec, tokens, arguments, brackets):
    data = text.encode(codec)
    literal = _token.sub("", text)
    if (sorted(_token.findall(text)) != tokens or re.search(r"[{}]", literal)
            or literal.count("%s") != arguments or literal.count("[%s]") != brackets
            or literal.count("%") != arguments or len(data) >= 128
            or any(b in data for b in (0, 0x14, 0x15, 0x16))
            or (tokens and data.count(b"{") != len(tokens))):
        raise ValueError(f"Unexpected tutorial format ({codec}) {text!r}")
    # The runtime expands brace tokens before native formatting of %s.
    # Each logical action is stored as a five-byte binding tag.
    if len(literal.encode(codec)) + 5 * len(tokens) >= 128:
        raise ValueError(f"Tutorial caption too long ({codec}) {text!r}")
    return '"' + ''.join(f'\\{b:03o}' for b in data) + '"'


def header(path):
    # Token-free rows are immutable and need no writable scratch buffer.
    order = sorted(range(len(_messages)), key=lambda i: not _token.search(_messages[i][0]))
    slots = {old: new for new, old in enumerate(order)}
    if len(order) > 256 or len(phrases) != 13:
        raise ValueError("Unexpected tutorial dimensions")
    dynamic = 0
    rows = []
    for index in order:
        row = _messages[index]
        tokens = sorted(_token.findall(row[0]))
        dynamic += bool(tokens)
        args, brackets = row[0].count("%s"), row[0].count("[%s]")
        lines = [_quote(line, codec, tokens, args, brackets)
                 for line, (codec, _) in zip(row, phrases, strict=True)]
        rows.append("    {" + ",".join(lines) + "}")
    table = []
    if not _NO_ARGUMENT <= _keys.keys():
        raise ValueError("Unknown tutorial key in the argument table")
    for name, index in sorted(_keys.items()):
        line = _messages[index][0]
        args = 0 if name in _NO_ARGUMENT else (
            2 if name in ("CGAME_PICKUPNEWWEAPON", "CGAME_PICKUPAMMO") else 1)
        hud = name.startswith(("CGAME_STANCEHINT_", "CGAME_PICKUP", "CGAME_USE", "CGAME_SWAP", "GMI_CGAME_")) or "HINTSTR_" in name
        if (not _NAMES.fullmatch(name) or line.count("%s") != args
                or (hud and line.count("[%s]") != 1)):
            raise ValueError(f"Unexpected tutorial arguments for {name}")
        table.append(f'    {{"{name}", {slots[index]}}}')
    cues = []
    for kind, desktop in _SPANISH_CUES.items():
        name = "SCRIPT_HINT_" + kind
        if kind == "ADSSTOP":
            button = "Suelta %s para dejar de apuntar."
        else:
            key = "SCRIPT_HINT_HOLDDOWNADSKEY" if kind == "ADSKEY" else name
            button = _messages[_keys[key]][4]
        kb = _quote(desktop, phrases[4][0], [], 1, 1)
        # The paired CGAME template must retain brackets for cgame's
        # formatter. The script already passes one whole binding tag.
        pad = _quote(button.replace("[%s]", "%s"), phrases[4][0], [], 1, 0)
        action = {"PRONEKEY": "Prone", "HOLDDOWNPRONEKEY": "Prone",
                  "CROUCHKEY": "Crouch", "STANDKEY": "Jump",
                  "JUMPSTANDKEY": "Jump"}.get(kind, "Aim" if "ADS" in kind else "Use")
        cues.append(f'    {{"{name}", {kb}, {pad}, pad::{action}, {int(kind == "ADSKEY")}}}')
    result = _CPP.replace("@DYNAMIC@", str(dynamic)).replace("@COUNT@", str(len(rows)))
    result = result.replace("@LINES@", ",\n".join(rows)).replace("@KEYS@", ",\n".join(table))
    result = result.replace("@CUES@", ",\n".join(cues))
    Path(path).write_text(result, encoding="ascii", newline="\n")
