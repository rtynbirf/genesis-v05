#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Валидатор производственного конвейера «А ПОЧЕМУ?» (ТЗ v1.1).

Запуск из корня репозитория:
    python3 GENESIS/production/apo-chemu/validate_pipeline.py
    python3 GENESIS/production/apo-chemu/validate_pipeline.py --config PATH

Проверяет:
  1) PRODUCTION_PIPELINE.json корректен; статусы ворот — из словаря; даты PASS — ISO;
  2) у PASS/FAIL/BLOCKED есть доказательства (существующие непустые файлы);
  3) цепочку: PASS не ставится через пропущенные ворота;
  4) наличие обязательных артефактов конвейера;
  5) обязательные разделы карточек науки/безопасности и сценариев;
  6) покрытие матрицы гардероба всеми пятью персонажами;
  7) наличие реестров решений и замечаний;
  8) базис консистентности счётчиков: множество изделий = обязательному списку;
     набор ворот каждого изделия = каталогу G0–G7; progress_snapshot равен
     пересчитанному из products[*].gates (единый источник истинности — сами статусы).

Коды выхода:
  0 — все ворота всех изделий PASS (готовность к релизу);
  1 — производство идёт: есть непройденные ворота или нарушения (рабочее состояние);
  2 — конфигурация сломана (нет/битый pipeline.json или несогласованный базис счётчиков).
"""
import json
import sys
import argparse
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
    # базис v2026-12-20 (AGENT 1): изделие добавлено по факту pipeline.json (DRAFT, все ворота NOT_STARTED)
    'apo-chemu-004': [
        'EPISODE_004_RESEARCH_DOSSIER.md',
        'EPISODE_004_SAFETY_CARD.md',
        'EPISODE_004_SCREENPLAY_v1.md',
        'EPISODE_004_STORYBOARD_v1.md',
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


def recompute_baseline(products):
    """Пересчёт счётчиков из фактических статусов products[*].gates (источник истинности)."""
    total = passed = blocked = not_started = failed = 0
    for prod in products.values():
        for gate in GATES:
            st = (prod.get('gates') or {}).get(gate, {}).get('status')
            total += 1
            if st == 'PASS':
                passed += 1
            elif st == 'BLOCKED':
                blocked += 1
            elif st == 'FAIL':
                failed += 1
            else:
                not_started += 1
    pct = round(passed * 100.0 / total, 2) if total else 0.0
    return {'total_gates': total, 'passed': passed, 'blocked': blocked,
            'not_started': not_started, 'failed': failed, 'gate_coverage_pct': pct}


def check_baseline(cfg):
    """Базис счётчиков: несогласованность = сломанная конфигурация (exit 2)."""
    problems = []
    products = cfg.get('products') or {}
    extra = sorted(set(products) - set(REQUIRED_PRODUCTS))
    absent = sorted(set(REQUIRED_PRODUCTS) - set(products))
    if extra:
        problems.append('изделия вне обязательного списка: ' + ', '.join(extra))
    if absent:
        problems.append('обязательные изделия отсутствуют в pipeline.json: ' + ', '.join(absent))
    for pid, prod in products.items():
        gates = prod.get('gates') or {}
        wrong = sorted(set(gates) - set(GATES))
        missing = sorted(set(GATES) - set(gates))
        if wrong:
            problems.append(f'{pid}: ворота вне каталога G0–G7: ' + ', '.join(wrong))
        if missing:
            problems.append(f'{pid}: нет обязательных ворот: ' + ', '.join(missing))
    snap = cfg.get('progress_snapshot') or {}
    fact = recompute_baseline(products)
    for key in ('total_gates', 'passed', 'blocked', 'not_started'):
        if key in snap and snap.get(key) != fact[key]:
            problems.append(f'progress_snapshot.{key}={snap.get(key)} != пересчитанному {fact[key]} '
                            f'(источник истинности — статусы products[*].gates)')
    if 'gate_coverage_pct' in snap:
        try:
            if abs(float(snap['gate_coverage_pct']) - fact['gate_coverage_pct']) > 0.01:
                problems.append(f'progress_snapshot.gate_coverage_pct={snap["gate_coverage_pct"]} '
                                f'!= пересчитанному {fact["gate_coverage_pct"]}')
        except (TypeError, ValueError):
            problems.append('progress_snapshot.gate_coverage_pct не число')
    return problems, fact


def main():
    parser = argparse.ArgumentParser(description='Валидатор производственного конвейера «А ПОЧЕМУ?»')
    parser.add_argument('--config', default=str(CFG), help='путь к pipeline JSON (по умолчанию — канонический)')
    args = parser.parse_args()
    config_path = pathlib.Path(args.config)
    print('== ВАЛИДАТОР КОНВЕЙЕРА «А ПОЧЕМУ?» (ТЗ v1.1) ==')
    if not config_path.exists():
        print('КРИТИЧНО: не найден', config_path)
        sys.exit(2)
    try:
        cfg = json.loads(config_path.read_text(encoding='utf-8'))
    except Exception as exc:
        print('КРИТИЧНО: битый JSON:', exc)
        sys.exit(2)
    products = cfg.get('products') or {}
    if not products:
        print('КРИТИЧНО: в pipeline.json нет изделий (products)')
        sys.exit(2)
    print('Конфигурация:', config_path.name, '| версия:', cfg.get('version'))

    baseline_problems, fact = check_baseline(cfg)
    if baseline_problems:
        print('\n== БАЗИС СЧЁТЧИКОВ: НЕСОГЛАСОВАН ==')
        for item in baseline_problems:
            print('   X', item)
        print('\n== ИТОГ ==')
        print('Нарушений:', len(baseline_problems))
        print('КРИТИЧНО: базис счётчиков не согласован с фактическим набором изделий и статусов')
        sys.exit(2)
    print(f'\n-- Базис счётчиков: OK ({fact["passed"]}/{fact["total_gates"]} PASS, '
          f'NOT_STARTED {fact["not_started"]}, BLOCKED {fact["blocked"]}, FAIL {fact["failed"]}, '
          f'{fact["gate_coverage_pct"]}% покрытия ворот) --')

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

    release_ready = True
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
    if release_ready and not errors:
        print('ГОТОВНОСТЬ К РЕЛИЗУ: ДА (все ворота всех изделий PASS)')
        code = 0
    else:
        print('ГОТОВНОСТЬ К РЕЛИЗУ: НЕТ (производство идёт — это честное рабочее состояние)')
        code = 1
    sys.exit(code)


if __name__ == '__main__':
    main()
