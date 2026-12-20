# -*- coding: utf-8 -*-
"""Машинная проверка хронометража EPISODE_004_STORYBOARD_v2.md.

Проверяет: (1) сумма планов каждой сцены = длине сцены сценария v2.0;
(2) сумма сцен = 280 с (цель 4:40); (3) границы сцен непрерывны 00:00→04:40.
"""
import re
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / "GENESIS" / "production" / "apo-chemu"
DOC = ROOT / "EPISODE_004_STORYBOARD_v2.md"

# длительность сцен из сценария v2.0 (редакторский замок)
SCRIPT_SCENES = {
    1: ("00:00", "00:30"), 2: ("00:30", "01:05"), 3: ("01:05", "01:35"),
    4: ("01:35", "02:15"), 5: ("02:15", "02:50"), 6: ("02:50", "03:20"),
    7: ("03:20", "03:55"), 8: ("03:55", "04:20"), 9: ("04:20", "04:40"),
}


def t2s(t: str) -> int:
    m, s = t.split(":")
    return int(m) * 60 + int(s)


def main() -> int:
    text = DOC.read_text(encoding="utf-8")
    errors = []
    scene_shots: dict[int, list[int]] = {}
    cur = None
    for line in text.splitlines():
        m = re.match(r"^## Сцена (\d) —", line)
        if m:
            cur = int(m.group(1))
            scene_shots[cur] = []
            continue
        if cur is not None:
            m = re.match(r"^\| \d+\.(\d+) \((\d+) с\)", line)
            if m:
                scene_shots[cur].append(int(m.group(2)))

    total = 0
    for sc, (a, b) in sorted(SCRIPT_SCENES.items()):
        length = t2s(b) - t2s(a)
        shots = scene_shots.get(sc, [])
        s = sum(shots)
        total += s
        status = "OK" if s == length and len(shots) > 0 else "FAIL"
        print(f"Сцена {sc}: сценарию {length} с · планов {len(shots)} · сумма {s} с → {status}")
        if s != length or not shots:
            errors.append(sc)

    print(f"ИТОГО: {total} с = {total // 60}:{total % 60:02d} (цель 4:40 = 280 с) → "
          + ("OK" if total == 280 else "FAIL"))
    # непрерывность границ
    bounds = sorted(SCRIPT_SCENES.values())
    for (a1, b1), (a2, b2) in zip(bounds, bounds[1:]):
        if b1 != a2:
            errors.append(f"разрыв {b1}->{a2}")
    if total != 280:
        errors.append("total")
    if errors:
        print("ОШИБКИ:", errors)
        return 1
    print("ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
