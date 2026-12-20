#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Регрессионные тесты базиса счётчиков валидатора конвейера (AGENT 1, #148/roadmap).

Доказывают: валидатор ОТВЕРГАЕТ несогласованные счётчики (exit 2) и ПРИНИМАЕТ
согласованный снапшот (рабочее состояние, exit 1 при 0 нарушений).

Запуск из корня репозитория:
    python3 GENESIS/production/apo-chemu/test_production_baseline.py
"""
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
VALIDATOR = HERE / 'validate_pipeline.py'
CANON = HERE / 'PRODUCTION_PIPELINE.json'
GATES = ['G0', 'G1', 'G2', 'G3', 'G4', 'G5', 'G6', 'G7']

failures = []


def run(config_path):
    r = subprocess.run([sys.executable, str(VALIDATOR), '--config', str(config_path)],
                       capture_output=True, text=True, cwd=str(HERE))
    return r.returncode, r.stdout + r.stderr


def make_fixture(mutator):
    cfg = json.loads(CANON.read_text(encoding='utf-8'))
    mutator(cfg)
    f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8')
    json.dump(cfg, f, ensure_ascii=False, indent=2)
    f.close()
    return f.name


def check(name, cond, detail=''):
    if cond:
        print(f'   OK {name}')
    else:
        failures.append(name)
        print(f'   X {name} — {detail}')


def recompute(cfg):
    """Семантика повторяет recompute_baseline валидатора: FAIL учитывается отдельно."""
    total = passed = blocked = not_started = failed = 0
    for prod in cfg['products'].values():
        for g in GATES:
            st = prod['gates'][g]['status']
            total += 1
            if st == 'PASS':
                passed += 1
            elif st == 'BLOCKED':
                blocked += 1
            elif st == 'FAIL':
                failed += 1
            else:
                not_started += 1
    return {'total_gates': total, 'passed': passed, 'blocked': blocked,
            'not_started': not_started, 'gate_coverage_pct': round(passed * 100.0 / total, 2)}


def main():
    print('== ТЕСТЫ БАЗИСА СЧЁТЧИКОВ (validate_pipeline.py) ==')

    # 1. Канонический снапшот согласован → валидатор принимает (exit 1, 0 нарушений)
    code, out = run(CANON)
    check('канонический базис принят (exit 1, 0 нарушений)',
          code == 1 and 'Нарушений: 0' in out and 'Базис счётчиков: OK' in out,
          f'exit={code}')
    fact = recompute(json.loads(CANON.read_text(encoding='utf-8')))
    check('канон: 4 изделия × 8 ворот = 32, PASS 20, 62.5%',
          fact['total_gates'] == 32 and fact['passed'] == 20 and fact['gate_coverage_pct'] == 62.5,
          f'факт={fact}')

    # 2. Устаревший снапшот (24 вместо 32) → отвергнут
    def stale(cfg):
        cfg['progress_snapshot']['total_gates'] = 24
        cfg['progress_snapshot']['gate_coverage_pct'] = 83.33
    code, out = run(make_fixture(stale))
    check('снапшот 24/83.33 отвергнут (exit 2)', code == 2 and 'НЕСОГЛАСОВАН' in out, f'exit={code}')
    check('сообщение указывает источник истинности', 'products[*].gates' in out)

    # 3. Ложный PASS без пересчёта снапшота → отвергнут
    def fake_pass(cfg):
        g = cfg['products']['apo-chemu-004']['gates']['G0']
        g['status'] = 'PASS'
    code, out = run(make_fixture(fake_pass))
    check('PASS без снапшота отвергнут (exit 2)', code == 2, f'exit={code}')

    # 4. Лишнее изделие → отвергнуто
    def extra_product(cfg):
        base = json.loads(json.dumps(cfg['products']['apo-chemu-004']))
        base['title'] = 'Фантомное изделие'
        cfg['products']['apo-chemu-999'] = base
    code, out = run(make_fixture(extra_product))
    check('изделие вне обязательного списка отвергнуто (exit 2)',
          code == 2 and 'apo-chemu-999' in out, f'exit={code}')

    # 5. Пропущенные ворота → отвергнуты
    def missing_gate(cfg):
        del cfg['products']['apo-chemu-004']['gates']['G7']
    code, out = run(make_fixture(missing_gate))
    check('нет G7 → отвергнуто (exit 2)', code == 2 and 'G7' in out, f'exit={code}')

    # 6. Согласованный пересчитанный снапшот с FAIL-статусами → принят (exit 1)
    def consistent(cfg):
        cfg['products']['apo-chemu-004']['gates']['G0']['status'] = 'FAIL'
        cfg['products']['apo-chemu-004']['gates']['G0']['evidence'] = ['EPISODE_004_RESEARCH_DOSSIER.md']
        cfg['progress_snapshot'] = recompute(cfg)
    code, out = run(make_fixture(consistent))
    check('согласованный снапшот с FAIL принят (exit 1, 0 нарушений)',
          code == 1 and 'Нарушений: 0' in out, f'exit={code}')

    print()
    if failures:
        print(f'ИТОГ: FAIL ({len(failures)}): {"; ".join(failures)}')
        sys.exit(1)
    print('ИТОГ: ALL TESTS PASS (6)')


if __name__ == '__main__':
    main()
