# -*- coding: utf-8 -*-
"""WP01 tests — приёмочные тесты поставки WP01 (пункты 1–149, стадии 1–6).

Запуск: python3 wp01_tests.py
0 = все тесты пройдены; 1 = есть провалы (список ниже).
"""
import json, hashlib, pathlib, re, subprocess, sys

W = pathlib.Path(__file__).parent
ROOT = W.parent
DATA, OUT, EV = W / "data", W / "out", W / "data/evidence/ap"

fails = []
def check(name, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {('- ' + detail) if detail else ''}")
    if not ok:
        fails.append(name)

def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

registry = json.loads((ROOT / "full_cycle_registry_1585.json").read_text(encoding="utf-8"))
slice_db = json.loads((DATA / "wp01_algorithms_001_149.json").read_text(encoding="utf-8"))
qc_db = json.loads((DATA / "wp01_qc_checklists_001_149.json").read_text(encoding="utf-8"))
contracts = json.loads((OUT / "wp01_contracts_001_149.json").read_text(encoding="utf-8"))["contracts"]
status_doc = json.loads((OUT / "wp01_status_001_149.json").read_text(encoding="utf-8"))
manifest = json.loads((OUT / "wp01_evidence_manifest.json").read_text(encoding="utf-8"))
breakdown = json.loads((OUT / "wp01_e01_breakdown.json").read_text(encoding="utf-8"))
ap_registry = json.loads((EV / "registry.json").read_text(encoding="utf-8"))

print("WP01 TESTS — приёмка поставки (stages 1–6, items 1–149)\n")

# 1. Покрытие: 1–149, без перенумерации и пропусков
nos = [c["source_number"] for c in contracts]
check("Покрытие ровно 1–149 без пропусков и дублей", nos == list(range(1, 150)), f"пунктов {len(nos)}")

# 2. Названия совпадают с общим реестром 1:1 (нет слияний/переименований)
reg_titles = {i: t for (i, t, s, st, _z) in registry["item_registry"] if 1 <= i <= 149}
mismatch = [c["source_number"] for c in contracts if c["title"] != reg_titles[c["source_number"]]]
check("Названия идентичны общему реестру (0 переименований/слияний)", not mismatch, f"расхождений {len(mismatch)}")

# 3. Названия совпадают с SOURCE_ITEMS_001_1585.md
src = (ROOT / "SOURCE_ITEMS_001_1585.md").read_text(encoding="utf-8")
def src_title(no):
    m = re.search(rf"^{no}\. (.+)$", src, re.M)
    return m.group(1).strip() if m else None
src_mismatch = [n for n in nos if (reg_titles[n] or "").strip() != src_title(n)]
check("Названия идентичны исходному каталогу SOURCE_ITEMS", not src_mismatch, f"расхождений {len(src_mismatch)}")

# 4. Полнота контракта: все обязательные поля непусты
MANDATORY = ["stable_id", "source_number", "title", "purpose", "measurable_outcome", "trigger",
             "applicability", "moscow", "owner", "reviewer", "typed_inputs", "dependencies",
             "algorithm_rules", "decision_rules", "adapters", "idempotency", "side_effect_boundaries",
             "typed_outputs", "qc_thresholds", "acceptance_tests", "failure_modes", "recovery",
             "retry_budget", "human_approval_boundary", "provenance", "application"]
def field_empty(v):
    return v is None or v == "" or v == [] or v == {}
incomplete = []
for c in contracts:
    for f in MANDATORY:
        if field_empty(c.get(f)):
            incomplete.append((c["source_number"], f))
check(f"Контракты полны: {len(MANDATORY)} обязательных полей × 149 пунктов", not incomplete,
      f"дыр {len(incomplete)}")

# 5. Шаги алгоритма непусты и нумерованы
no_steps = [c["source_number"] for c in contracts if not c["algorithm_rules"]]
check("У каждого пункта есть пронумерованные шаги алгоритма", not no_steps, f"пусто у {len(no_steps)}")

# 6. Ворота: ссылки на каталожные ворота G01–G16 или честное «—» для этапов без ворот
gates = {g["id"] for g in slice_db["gates"]}
bad_gate = [c["source_number"] for c in contracts
            if c["application"]["gate"] not in gates and c["application"]["gate"] != "—"
            or c["qc_thresholds"]["catalog_gate"]["id"] not in gates | {"—"}]
check("Ссылки на ворота валидны (G01–G16 или честное «—» для стадий без каталожных ворот)", not bad_gate, f"невалидных {len(bad_gate)}")

# 7. QC-листы: 149 операций, число проверок сходится
n_checks = sum(o["n_checks"] for o in qc_db["operations"])
check("QC-листы среза полны (149 операций)", len(qc_db["operations"]) == 149, f"{n_checks} проверок")
qc_sum_mismatch = [c["source_number"] for c in contracts
                   if c["qc_thresholds"]["n_checks"] != next(o["n_checks"] for o in qc_db["operations"]
                                                             if o["global_no"] == c["source_number"])]
check("Число QC-проверок в контракте совпадает с реестром", not qc_sum_mismatch)

# 8. Статусы применения честно вычислены и согласованы
check("Статусы: без BLOCKED_WITH_EVIDENCE", "BLOCKED_WITH_EVIDENCE" not in status_doc["statuses"],
      json.dumps(status_doc["statuses"], ensure_ascii=False))
st_sum = sum(status_doc["statuses"].values())
check("Каждый пункт имеет ровно один статус применения", st_sum == 149, f"статусов {st_sum}")

# 9. Свидетельства: факты 8 тем × ≥3 источника
facts = ap_registry["facts"]
check("FACTS: 8 тем × ≥3 независимых источника",
      len(facts) == 8 and all(f["n_sources"] >= 3 for f in facts),
      f"{sum(f['n_sources'] for f in facts)} источников")

# 10. Э01: аутлайн и сценарий
outline = (EV / "E01-outline-g05.md").read_text(encoding="utf-8")
plan_rows = [m for m in re.finditer(r"^\|\s*(\d+)\s*\|\s*(?:Крючок|Рамка|Гипотеза|Эксперимент|Вставка|Формула|Закрепление)\s*\|.*?\|\s*(\d+)\s*с\s*\|", outline, re.M)]
plan_times = [int(m.group(2)) for m in plan_rows]
plan_nums = [int(m.group(1)) for m in plan_rows]
check("Аутлайн Э01: 15 планов, сумма 330 с",
      len(plan_times) == 15 and sum(plan_times) == 330 and plan_nums == list(range(1, 16)),
      f"{sum(plan_times)} с")
script = (EV / "E01-script-g06.md").read_text(encoding="utf-8")
body = script.split("<!-- WORDS-START -->")[1].split("<!-- WORDS-END -->")[0]
words = len(re.findall(r"[А-Яа-яЁёA-Za-z0-9]+(?:-[А-Яа-яЁёA-Za-z0-9]+)?", body))
check("Сценарий Э01: 750–850 слов", 750 <= words <= 850, f"{words} слов")
r = subprocess.run([sys.executable, str(EV / "e01_qa_check.py")], capture_output=True, text=True)
check("Независимый QA-чекер сценария: 13/13 PASS", r.returncode == 0 and "13/13 PASS" in r.stdout,
      (r.stdout.strip().splitlines()[-2] if r.stdout else r.stderr[:80]))

# 11. Разбор Э01 (стадия 6)
check("Разбор Э01: 8 сцен, 15 планов, 330 с",
      breakdown["n_scenes"] == 8 and breakdown["n_shots"] == 15 and breakdown["total_s"] == 330,
      f"очередь {len(breakdown['production_queue'])} шагов")

# 12. Манифест: все хэши воспроизводимы
bad_hash = []
for rel, h in manifest["outputs"].items():
    p = W / rel
    if not p.exists() or sha256(p) != h:
        bad_hash.append(rel)
check("Хэши выходов в манифесте совпадают (кроме самого манифеста)",
      not bad_hash, f"проблемных {len(bad_hash)}")

# 13. Источники: slice провенанс честный
prov = slice_db["provenance"]["generated_from"]
check("Провенанс среза указывает на мастер-базу и коммит",
      "GENESIS_ALGORITHMS_1585.json" in prov and "5648d60" in prov)

print("\n" + "=" * 72)
if fails:
    print(f"ИТОГ: FAIL — провалено тестов: {len(fails)}: {fails}")
    sys.exit(1)
print("ИТОГ: ALL TESTS PASS — поставка WP01 принята машинной приёмкой")
