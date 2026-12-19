#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Валидатор производственного конвейера «А ПОЧЕМУ?» (ТЗ v1.1).

Запуск из корня репозитория:
    python3 GENESIS/production/apo-chemu/validate_pipeline.py

Проверяет:
  1) PRODUCTION_PIPELINE.json корректен; статусы ворот — из словаря; даты PASS — ISO;
  2) у PASS/FAIL/BLOCKED есть доказательства (существующие непустые файлы);
  3) цепочку: PASS не ставится через пропущенные ворота;
  4) наличие обязательных артефактов конвейера;
  5) обязательные разделы карточек науки/безопасности и сценариев;
  6) покрытие матрицы гардероба всеми пятью персонажами;
  7) наличие реестров решений и замечаний.

Коды выхода:
  0 — все ворота всех изделий PASS (готовность к релизу);
  1 — производство идёт: непройденные ворота без нарушений целостности;
  2 — конфигурация сломана (нет/битый pipeline.json или пустой products);
  3 — нарушения целостности/контракта: ошибки evidence, статусов или артефактов.
"""
import json
import sys
import datetime
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
CFG = ROOT / 'PRODUCTION_PIPELINE.json'

GATES = ['G0', 'G1', 'G2', 'G3', 'G4', 'G5', 'G6', 'G7']
GATE_NAMES = {
    'G0': 'Научная идея', 'G1': 'Безопасность', 'G2': 'Сценарий', 'G3': 'Режиссура',
    'G4': 'Звук', 'G5': 'Аниматик', 'G6': 'Финальный выпуск', 'G7': 'Релиз',
}
VALID = {'PASS', 'FAIL', 'BLOCKED', 'NOT_STARTED'}

REQUIRED_GLOBAL = [
    'PRODUCTION_TZ_ADDENDUM_v1_1.md',
    'ROADMAP_v1.1.md',
    'PRODUCTION_GATES_G0_G7.md',
    'PRODUCTION_PIPELINE_README.md',
    'DECISIONS_LOG.md',
    'ISSUES_LOG.md',
    'CHARACTER_BIBLE.md',
    'CHARACTER_MODEL_SHEETS_SPEC.md',
    'CHARACTER_WARDROBE_SYSTEM.md',
    'MUSIC_SONG_SOUND_SYSTEM.md',
    'WARDROBE_MATRIX_v1_1.md',
]

REQUIRED_PRODUCTS = {
    'apo-chemu-001': [
        'EPISODE_001_SCIENCE_CARD_v2.md',
        'EPISODE_001_SAFETY_CARD.md',
        'EPISODE_001_SCREENPLAY_v2.md',
        'EPISODE_001_SCREENPLAY.md',
        'PILOT_001_SCIENCE_SAFETY_REVIEW.md',
        'EPISODE_001_STORYBOARD.md',
        'PILOT_001_ANIMATIC_TIMING.md',
        'episodes/apo-chemu-001.json',
    ],
    'apo-chemu-002': [
        'EPISODE_002_SCREENPLAY.md',
        'pilot-02-why-bubbles-have-colors.md',
        'episodes/apo-chemu-002.json',
    ],
    'apo-chemu-003': [
        'EPISODE_003_SCIENCE_CARD.md',
        'EPISODE_003_SAFETY_CARD.md',
        'EPISODE_003_SCREENPLAY_v1.md',
        'PILOT_003_AUDIO_CUE_SHEET.md',
    ],
}

MARKERS = {
    'EPISODE_001_SCIENCE_CARD_v2.md': ['Источник', 'Границы применимости'],
    'EPISODE_003_SCIENCE_CARD.md': ['Источник', 'Границы применимости', 'ОТКРЫТО'],
    'EPISODE_001_SAFETY_CARD.md': ['Риски', 'Меры', 'Рекомендации зрителям'],
    'EPISODE_003_SAFETY_CARD.md': ['Риски', 'Меры', 'Рекомендации зрителям'],
    'EPISODE_001_SCREENPLAY_v2.md': ['Драматургическая функция', 'Тайминг'],
    'EPISODE_003_SCREENPLAY_v1.md': ['Драматургическая функция', 'Тайминг'],
    'WARDROBE_MATRIX_v1_1.md': ['Тим', 'Мира', 'Бип', 'Пиксель', 'Бублик'],
}

errors = []


def is_iso_date(value):
    try:
        datetime.date.fromisoformat(str(value))
        return True
    except Exception:
        return False


def check_file(rel):
    path = ROOT / rel
    if not path.exists():
        return f'нет файла: {rel}'
    if path.stat().st_size == 0:
        return f'пустой файл: {rel}'
    return None


def validate_visual_authority(products):
    """Return release blockers while preserving historical gate records."""
    authority = ROOT / 'VISUAL_CANON_AUTHORITY.md'
    if not authority.is_file():
        return ['visual authority: VISUAL_CANON_AUTHORITY.md отсутствует; единый канон не подтверждён']
    text = authority.read_text(encoding='utf-8')
    if 'Status: OWNER_DECISION_REQUIRED' not in text:
        return []
    blockers = []
    for pid, product in products.items():
        gates = product.get('gates') or {}
        g3 = gates.get('G3') or {}
        if g3.get('status') == 'PASS':
            blockers.append(
                f'{pid}/G3: визуальный канон неоднозначен; релиз заблокирован до авторизованного решения '
                'и проверки downstream-ассетов'
            )
    return blockers

def classify_exit_code(has_integrity_errors, release_ready):
    """Keep normal work-in-progress distinct from broken evidence/contracts."""
    if has_integrity_errors:
        return 3
    if release_ready:
        return 0
    return 1



def main():
    print('== ВАЛИДАТОР КОНВЕЙЕРА «А ПОЧЕМУ?» (ТЗ v1.1) ==')
    if not CFG.exists():
        print('КРИТИЧНО: не найден', CFG)
        sys.exit(2)
    try:
        cfg = json.loads(CFG.read_text(encoding='utf-8'))
    except Exception as exc:
        print('КРИТИЧНО: битый JSON:', exc)
        sys.exit(2)
    products = cfg.get('products') or {}
    if not products:
        print('КРИТИЧНО: в pipeline.json нет изделий (products)')
        sys.exit(2)
    print('Конфигурация: PRODUCTION_PIPELINE.json | версия:', cfg.get('version'))
    visual_blockers = validate_visual_authority(products)

    total_files = len(REQUIRED_GLOBAL) + sum(len(v) for v in REQUIRED_PRODUCTS.values())
    missing = []
    for rel in REQUIRED_GLOBAL:
        err = check_file(rel)
        if err:
            missing.append(err)
    for pid, files in REQUIRED_PRODUCTS.items():
        for rel in files:
            err = check_file(rel)
            if err:
                missing.append(err)
    if missing:
        print(f'\n-- Обязательные артефакты: ПРОВАЛ ({len(missing)} из {total_files}) --')
        for item in missing:
            print('   X', item)
            errors.append(item)
    else:
        print(f'\n-- Обязательные артефакты: OK ({total_files}/{total_files} файлов) --')

    print('\n-- Обязательные разделы документов --')
    for rel, marks in MARKERS.items():
        path = ROOT / rel
        if not path.exists():
            message = f'нет файла для проверки разделов: {rel}'
            errors.append(message)
            print('   X', message)
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        absent = [m for m in marks if m not in text]
        if absent:
            message = f'{rel}: нет разделов: {", ".join(absent)}'
            errors.append(message)
            print('   X', message)
        else:
            print(f'   OK {rel}: все разделы на месте')

    release_ready = not bool(visual_blockers)
    if visual_blockers:
        print('\n-- БЛОКЕРЫ ВИЗУАЛЬНОГО КАНОНА (релиз запрещён) --')
        for blocker in visual_blockers:
            print('   BLOCKED', blocker)
    print('\n-- Ворота изделий --')
    for pid in sorted(products):
        prod = products[pid]
        gates = prod.get('gates') or {}
        title = prod.get('title', '')
        print(f'\n   ИЗДЕЛИЕ {pid} · {title}')
        considered = True
        for gate in GATES:
            item = gates.get(gate) or {}
            status = item.get('status')
            if status not in VALID:
                message = f'{pid}/{gate}: недопустимый статус {status!r}'
                errors.append(message)
                print(f'   X {gate} {GATE_NAMES[gate]}: статус {status!r} недопустим')
                release_ready = False
                continue
            evidence = item.get('evidence') or []
            suffix = ''
            if status in {'PASS', 'FAIL', 'BLOCKED'}:
                bad = []
                if not evidence:
                    bad.append('доказательства не указаны')
                for rel in evidence:
                    err = check_file(rel)
                    if err:
                        bad.append(err)
                if status == 'PASS':
                    if not is_iso_date(item.get('date')):
                        bad.append('PASS требует дату в формате ISO (поле date)')
                    if not item.get('who'):
                        bad.append('PASS требует исполнителя (поле who)')
                    if not considered:
                        bad.append('PASS через пропущенные предыдущие ворота — запрещено')
                if bad:
                    suffix = ' | ПРОВАЛ: ' + '; '.join(bad)
                    errors.extend(f'{pid}/{gate}: {b}' for b in bad)
            if status != 'PASS':
                release_ready = False
            print(f'   {gate} {GATE_NAMES[gate]}: {status}{suffix}')
            considered = considered and status in {'PASS', 'FAIL', 'BLOCKED'}

    print('\n== ИТОГ ==')
    if errors:
        print(f'Нарушений: {len(errors)}')
        for item in errors:
            print('   -', item)
    else:
        print('Нарушений: 0')
    code = classify_exit_code(bool(errors), release_ready)
    if code == 0:
        print('ГОТОВНОСТЬ К РЕЛИЗУ: ДА (все ворота всех изделий PASS)')
    elif code == 1:
        print('ГОТОВНОСТЬ К РЕЛИЗУ: НЕТ (нормальное незавершённое производство; нарушений целостности нет)')
    else:
        print('ЦЕЛОСТНОСТЬ: FAIL (обнаружены нарушения; CI обязан завершиться ошибкой)')
    sys.exit(code)


if __name__ == '__main__':
    main()
