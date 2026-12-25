# DEAD ZONE: LAST SURVIVORS

3D FPS / survival horror. Godot **4.7.2**, GDScript. iPhone (Metal) і Windows.

## Запуск
1. Godot 4.7.2 → *Import* → `deadzone/project.godot`.
2. Перше відкриття імпортує ресурси (близько хвилини), далі **F5**.

## Керування (ПК)
WASD — рух · Shift — біг · Ctrl/C — присісти · Space — стрибок · ЛКМ — вогонь · ПКМ — приціл · R — перезарядка · 1/2/Q — зброя · G — граната · H — аптечка · E — дія · F — ліхтар · T — наказ загону · V — удар · Esc — пауза.
На iPhone: ліва половина — джойстик, права — огляд, кнопки на екрані.

## Збірка Windows
*Project → Export → Windows → Export Project* (потрібні export templates 4.7.2) → `DeadZone.exe` + `DeadZone.pck` поруч.

## Збірка iPhone (потрібен Mac з Xcode)
1. У пресеті **iOS** заміни `XXXXXXXXXX` на свій Apple Team ID, за потреби — Bundle ID.
2. *Export Project* → відкрий `DeadZone.xcodeproj`, обери iPhone (iOS 16+, чип A12+), **Run**.

## Структура
`core` — дані, збереження, звук, ефекти · `player`, `enemies`, `squad`, `world`, `ui` — гра · `tools` — генератори моделей, текстур і звуків · `dev` — автотести (в експорт не потрапляють).
