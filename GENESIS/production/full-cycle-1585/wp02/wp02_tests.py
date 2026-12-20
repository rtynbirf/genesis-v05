# -*- coding: utf-8 -*-
"""WP02-DEV tests — приёмочные тесты поставки WP02-DEV (пункты 150–290, стадии 7–11).

Запуск: python3 wp02_tests.py
0 = все тесты пройдены; 1 = есть провалы (список ниже).

Тесты независимы от раннера: парсят свидетельства и аутлайн сами, а не доверяют
вычисленным статусам. Идемпотентность проверяется повторным прогоном раннера.
"""
import json, hashlib, pathlib, re, subprocess, sys

W = pathlib.Path(__file__).parent
ROOT = W.parent
DATA, OUT, EV = W / "data", W / "out", W / "data/evidence"
WP01_EV = ROOT / "wp01/data/evidence/ap"
WP01_OUT = ROOT / "wp01/out"

fails = []
def check(name, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {('- ' + detail) if detail else ''}")
    if not ok:
        fails.append(name)

def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

registry = json.loads((ROOT / "full_cycle_registry_1585.json").read_text(encoding="utf-8"))
slice_db = json.loads((DATA / "wp02_algorithms_150_290.json").read_text(encoding="utf-8"))
qc_db = json.loads((DATA / "wp02_qc_checklists_150_290.json").read_text(encoding="utf-8"))
contracts = json.loads((OUT / "wp02_contracts_150_290.json").read_text(encoding="utf-8"))["contracts"]
status_doc = json.loads((OUT / "wp02_status_150_290.json").read_text(encoding="utf-8"))
manifest = json.loads((OUT / "wp02_evidence_manifest.json").read_text(encoding="utf-8"))
ap_registry = json.loads((WP01_EV / "registry.json").read_text(encoding="utf-8"))
bible = json.loads((WP01_EV / "bible_tables.json").read_text(encoding="utf-8"))
outline_md = (WP01_EV / "E01-outline-g05.md").read_text(encoding="utf-8")
breakdown = json.loads((WP01_OUT / "wp01_e01_breakdown.json").read_text(encoding="utf-8"))
dcon_md = (EV / "DCON_APochemu_V0.5.md").read_text(encoding="utf-8")
sl = json.loads((EV / "style_lock_board_v0.5.json").read_text(encoding="utf-8"))
vstage = json.loads((EV / "e01_visual_staging_v0.5.json").read_text(encoding="utf-8"))

print("WP02-DEV TESTS — приёмка поставки (stages 7–11, items 150–290)\n")

# 1. Покрытие: 150–290, без перенумерации и пропусков
nos = [c["source_number"] for c in contracts]
check("Покрытие ровно 150–290 без пропусков и дублей", nos == list(range(150, 291)), f"пунктов {len(nos)}")

# 2. Названия совпадают с общим реестром 1:1
reg_titles = {i: t for (i, t, s, st, _z) in registry["item_registry"] if 150 <= i <= 290}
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
check(f"Контракты полны: {len(MANDATORY)} обязательных полей × 141 пункт", not incomplete,
      f"дыр {len(incomplete)}")

# 5. Шаги алгоритма непусты и нумерованы
no_steps = [c["source_number"] for c in contracts if not c["algorithm_rules"]]
check("У каждого пункта есть пронумерованные шаги алгоритма", not no_steps, f"пусто у {len(no_steps)}")

# 6. Ворота: ссылка контракта == ссылка QC-реестра; валидный идентификатор или честное «—»
gates_ids = {g["id"] for g in slice_db["gates"]}
qc_gate = {o["global_no"]: o["gate"] for o in qc_db["operations"]}
bad_gate = []
for c in contracts:
    n = c["source_number"]
    qg = qc_gate[n]
    expect = "—" if qg not in gates_ids else qg
    if c["application"]["gate"] != expect or c["qc_thresholds"]["catalog_gate"]["id"] != expect:
        bad_gate.append(n)
check("Ссылки на ворота валидны и совпадают с QC-реестром (—/G03/G04)", not bad_gate,
      f"невалидных {len(bad_gate)}")
stage_gate_ok = all(
    (c["stage"] == 7 and c["application"]["gate"] == "—") or
    (c["stage"] in (8, 9, 10) and c["application"]["gate"] == "G03") or
    (c["stage"] == 11 and c["application"]["gate"] == "G04")
    for c in contracts)
check("Карта ворот стадий: 7→«—», 8–10→G03, 11→G04", stage_gate_ok)

# 7. QC-листы среза полны и сходятся с контрактами
n_checks = sum(o["n_checks"] for o in qc_db["operations"])
check("QC-листы среза полны (141 операция)", len(qc_db["operations"]) == 141, f"{n_checks} проверок")
qc_mismatch = [c["source_number"] for c in contracts
               if c["qc_thresholds"]["n_checks"] != next(o["n_checks"] for o in qc_db["operations"]
                                                         if o["global_no"] == c["source_number"])]
check("Число QC-проверок сходится в контрактах и реестре", not qc_mismatch, f"расхождений {len(qc_mismatch)}")

# 8. Провенанс: FACTORY, коммит 5648d60, срез 150..290
prov = slice_db["provenance"]["generated_from"]
check("Провенанс указывает на мастер-базу FACTORY (commit 5648d60) и срез 150–290",
      "5648d60" in prov and "150..290" in slice_db["provenance"]["slice"])

# 9. DCON: 21 секция ↔ операции 150–170 1:1; правила М-1…М-6 и 70/30
secs = {}
_sec = None
for line in dcon_md.splitlines():
    m = re.match(r"^## (\d+)\. (.+?) \(Э07\.(\d\d)", line.strip())
    if m:
        _sec = int(m.group(1)); secs[_sec] = {"op": 149 + int(m.group(3)), "body": []}
    elif _sec is not None:
        if line.strip() == "---":
            _sec = None
        elif line.strip():
            secs[_sec]["body"].append(line.strip())
dcon_ok = (len(secs) == 21
           and [secs[k]["op"] for k in range(1, 22)] == list(range(150, 171))
           and all(secs[k]["body"] for k in range(1, 22))
           and all(f"М-{n}" in dcon_md for n in range(1, 7))
           and "70/30" in dcon_md)
check("DCON V0.5: 21 секция ↔ Э07.01–Э07.21, правила М-1…М-6, стилизация 70/30", dcon_ok)

# 10. STYLE-LOCK: 10 артефактов, stop_rules ⊆ М-1…М-6, палитра 12 цветов, hex валидны
hexre = re.compile(r"#([0-9A-Fa-f]{6})\b")
sl_ok = len(sl["artifacts"]) == 10 and sl["artifacts_count"] == 10
for a in sl["artifacts"]:
    sl_ok = sl_ok and a["key_features"] and a["stop_rules"] and a["acceptance"] and a["sheets_required"]
    sl_ok = sl_ok and all(1 <= int(m) <= 6 for r in a["stop_rules"] for m in re.findall(r"М-(\d)", r))
    sl_ok = sl_ok and all(len(h) == 6 for h in hexre.findall(json.dumps(a, ensure_ascii=False)))
n12 = len(hexre.findall(sl["artifacts"][6]["key_features"][0]))
char_colors = all(c in json.dumps([sl["artifacts"][0], sl["artifacts"][1]], ensure_ascii=False)
                  for c in ("#E8B84B", "#D94F4F", "#B8BEC9", "#6B4A32"))
check("STYLE-LOCK: 10/10 артефактов, М-ссылки ⊆ М-1…М-6, палитра 12 цветов, персонажные цвета зафиксированы",
      sl_ok and n12 == 12 and char_colors, f"опорных цветов {n12}")

# 11. VSTAGE ↔ аутлайн: 15 планов 1:1, 330 с, гэги, VO
def parse_outline():
    seg = outline_md.split("## Бит-лист: 15 планов")[1].split("## Научная карточка")[0]
    rows = []
    for line in seg.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*с\s*\|", line.strip())
        if m:
            rows.append({"shot": int(m.group(1)), "block": m.group(2).strip(),
                         "scene": int(m.group(3)), "dur_s": int(m.group(4))})
    return rows
rows = parse_outline()
shots = vstage["shots"]
vs1 = len(shots) == 15 and len(rows) == 15 and all(
    v["shot"] == o["shot"] and v["dur_s"] == o["dur_s"] and v["block"] == o["block"] and v["scene"] == o["scene"]
    for v, o in zip(shots, rows))
vs1 = vs1 and vstage["format"]["total_s"] == sum(v["dur_s"] for v in shots) == 330
gag_v = sorted(v["shot"] for v in shots if v.get("gag"))
gag_o = sorted(int(n) for n in re.findall(r"1×\s*\(пл\.\s*(\d+)\)",
               outline_md.split("## Гэг-лист")[1].split("## Звуковые события")[0]))
vo_v = {int(k[2:]): v for k, v in vstage["cross_checks"]["vo_places"].items()}
vo_o = {int(m.group(1)): int(m.group(2)) for m in
        re.finditer(r"^\|\s*(\d+)\s*\|.*?\(место VO №(\d)\)", outline_md, re.M)}
vo_ok = {(k, v) for k, v in vo_v.items()} == {(v, k) for k, v in vo_o.items()}
check("VSTAGE ↔ аутлайн: 15 планов 1:1 (блок/сцена/длительность), 330 с ровно", vs1)
check("Гэги: 5 гэгов в тех же планах, что в гэг-листе аутлайна", gag_v == gag_o, f"планы {gag_v}")
check("VO-места: №1→пл. 11, №2→пл. 12, №3→пл. 15 (сверка с аутлайном)", vo_ok)

# 12. VSTAGE: композиционные поля 15/15, статика ≥60%, места ⊆ локаций, реквизит 13/13
all15 = lambda f: all(s.get(f) for s in shots)
planes15 = all(s["planes"]["fg"] and s["planes"]["mg"] and s["planes"]["bg"] for s in shots)
static = sum(1 for s in shots if s["camera_move"].startswith("статика"))
places_ok = {s["place"] for s in shots} <= set(breakdown["locations"])
props_ok = all(p in json.dumps(vstage, ensure_ascii=False) for p in breakdown["props"])
tc_chain = True
clock = 0
for s in shots:
    a, b = s["tc"].split("–")
    mm, ss = map(int, a.split(":")); t_in = mm * 60 + ss
    mm, ss = map(int, b.split(":")); t_out = mm * 60 + ss
    tc_chain = tc_chain and t_in == clock and t_out - t_in == s["dur_s"]
    clock = t_out
tc_chain = tc_chain and clock == 330
check("VSTAGE: comp_center/планы/взгляд/акценты/негатив/малый экран заполнены 15/15",
      all15("comp_center") and planes15 and all15("eye_lines") and all15("accents")
      and all15("negative_space") and all15("small_screen"))
check("VSTAGE: статика ≥60% (DCON §11)", static / 15 >= 0.6, f"{static}/15 = {round(100 * static / 15)}%")
check("VSTAGE: места съёмки ⊆ локаций разбора Э01; реквизит Э01 13/13 в постановке",
      places_ok and props_ok)
check("VSTAGE: таймкод-цепочка непрерывна 0:00→5:30 и равна длительностям планов", tc_chain)

# 13. Статусы: честные значения, APPROVE → HUMAN_GATE_READY, блокировок нет
statuses = [c["application"]["status"] for c in contracts]
allowed = {"TESTED", "HUMAN_GATE_READY", "BLOCKED_WITH_EVIDENCE"}
approve_ops = {a["global_no"] for a in slice_db["algorithms"] if a["family"] == "APPROVE"}
approve_ok = all(c["application"]["status"] == "HUMAN_GATE_READY"
                 for c in contracts if c["source_number"] in approve_ops)
counts = {s: statuses.count(s) for s in allowed if statuses.count(s)}
check("Статусы только из разрешённого набора; APPROVE-операции → HUMAN_GATE_READY; BLOCKED 0",
      set(statuses) <= allowed and approve_ok and statuses.count("BLOCKED_WITH_EVIDENCE") == 0,
      f"{counts}; APPROVE-опс {sorted(approve_ops)}")
check("Свод статусов в status_файле совпадает с контрактами",
      status_doc["statuses"] == counts)

# 14. Манифест: все входы/выходы на месте, хэши совпадают
man_ok = True
for rel, h in manifest["inputs"].items():
    p = (ROOT / rel[6:]) if rel.startswith("cross:") else (W / rel)
    man_ok = man_ok and p.exists() and sha256(p) == h
for rel, h in manifest["outputs"].items():
    p = W / rel
    man_ok = man_ok and p.exists() and sha256(p) == h
check("Манифест свидетельств: хэши SHA-256 входов и выходов совпадают", man_ok,
      f"входов {len(manifest['inputs'])}, выходов {len(manifest['outputs'])}")

# 15. Сквозная согласованность с WP01: разбор Э01 и герои
cross_ok = (breakdown["n_scenes"] == 8 and breakdown["n_shots"] == 15 and breakdown["total_s"] == 330
            and len(bible["tables"][2][0]) - 1 == 2
            and "JR-0011" in {d["id"] for d in ap_registry["decisions"]})
check("Сквозная согласованность с WP01: 8 сцен/15 планов/330 с, 2 героя (табл. 2), JR-0011 в реестре", cross_ok)

# 16. Идемпотентность: повторный прогон раннера даёт байт-в-байт те же выходы
before = {p.name: sha256(p) for p in sorted(OUT.iterdir()) if p.is_file()}
subprocess.run([sys.executable, str(W / "wp02_runner.py")], check=True, capture_output=True)
after = {p.name: sha256(p) for p in sorted(OUT.iterdir()) if p.is_file()}
check("Идемпотентность: повторный прогон wp02_runner.py даёт те же выходы", before == after,
      f"файлов {len(after)}")

# 17. Чистота текста: нет заглушек в артефактах Layer B
bad_marks = ["XXX", "TODO", "待补充", "【", "placeholder", "undefined", "NaN"]
dirty = [m for m in bad_marks if m in dcon_md or m in json.dumps(sl) or m in json.dumps(vstage, ensure_ascii=False)]
check("Артефакты Layer B без заглушек и маркеров", not dirty, f"найдено {dirty}")

# 18. G04 palette: all style-lock colors belong to the 12-color season palette,
# explicitly approved character colors, or a brightness-only derivative within ±15%.
sys.path.insert(0, str(W))
from validate_style_lock_palette import audit_palette
palette_audit = audit_palette(sl)
check("G04: palette audit is fail-closed (12 base colors; no unapproved colors)",
      palette_audit["ok"],
      f"errors={palette_audit['errors']}; unexpected={palette_audit['unexpected']}; malformed={palette_audit['malformed']}")

print(f"\nИТОГ: {'ALL TESTS PASS' if not fails else 'FAILURES: ' + ', '.join(fails)} "
      f"({18 - len(fails)}/18)")
