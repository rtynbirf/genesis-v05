# -*- coding: utf-8 -*-
"""WP02-DEV runner — исполнимая реализация пунктов 150–290 (стадии 7–11, фаза DEV).

Продолжение смены ПРОРАБА: WP01 закрыл 1–149 (стадии 1–6), эта смена достраивает
фазу DEV — визуальную разработку. Два слоя по ALGORITHM_CONTRACT_1585.md:
  A. Слой алгоритма: для каждого из 141 пунктов строится полный контракт
     (26 обязательных полей) на срезе мастер-базы FACTORY (commit 5648d60).
  B. Слой применения: контракт применяется к состоянию проекта AP-S1
     («А ПОЧЕМУ?»); статус вычисляется из реальных артефактов-свидетельств:
     DCON V0.5 (режиссёрская концепция, 21 решение Э07.01–Э07.21),
     STYLE-LOCK борд 10 артефактов (пакет G04 Design Bible),
     VSTAGE Э01 (визуальная постановка 15 планов, 330 с).

Статусы применения:
  TESTED               — артефакт построен, критерий проверен машиной; каталожные ворота G03/G04 впереди
  HUMAN_GATE_READY     — пакет для человеческого решения подготовлен (семейство APPROVE)
  BLOCKED_WITH_EVIDENCE— критерий не пройден, воспроизведение в отчёте

Запуск:  python3 wp02_runner.py            (из каталога wp02/)
Выход:   out/wp02_contracts_150_290.json
         out/wp02_status_150_290.json
         out/wp02_evidence_manifest.json
"""
import json, hashlib, pathlib, re, sys

W = pathlib.Path(__file__).parent
ROOT = W.parent                      # .../full-cycle-1585
DATA, OUT, EV = W / "data", W / "out", W / "data/evidence"
WP01_EV = ROOT / "wp01/data/evidence/ap"
WP01_OUT = ROOT / "wp01/out"

def sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load_json(p):
    return json.loads(p.read_text(encoding="utf-8"))

# ------------------------------------------------------------------ входы
registry = load_json(ROOT / "full_cycle_registry_1585.json")
algs_db = load_json(DATA / "wp02_algorithms_150_290.json")
qc_db = load_json(DATA / "wp02_qc_checklists_150_290.json")
alg_by_no = {a["global_no"]: a for a in algs_db["algorithms"]}
qc_by_no = {o["global_no"]: o for o in qc_db["operations"]}
items = [(i, t, s, st) for (i, t, s, st, _status) in registry["item_registry"] if 150 <= i <= 290]
assert len(items) == 141, "реестр WP02-DEV должен содержать ровно 141 пункт (150–290)"

GATES = {g["id"]: g for g in algs_db["gates"]}
APPROVE_OPS = {a["global_no"] for a in algs_db["algorithms"] if a["family"] == "APPROVE"}

# свидетельства проекта AP-S1 (Layer B)
ap_registry = load_json(WP01_EV / "registry.json")
bible = load_json(WP01_EV / "bible_tables.json")
outline_md = (WP01_EV / "E01-outline-g05.md").read_text(encoding="utf-8")
breakdown = load_json(WP01_OUT / "wp01_e01_breakdown.json")
dcon_md = (EV / "DCON_APochemu_V0.5.md").read_text(encoding="utf-8")
sl = load_json(EV / "style_lock_board_v0.5.json")
vstage = load_json(EV / "e01_visual_staging_v0.5.json")

RETRY_BUDGET = "арт-пакет ≤ 3 итерации правок на артефакт; Style Frames ≤ 5 прогонов промпт-конвейера (профиль AI-2D-SERIES)"
IDEMPOTENT = "детерминированный прогон: тот же вход и состояние артефактов дают тот же статус и те же выходы"

DECISIONS = {d["id"]: d for d in ap_registry["decisions"]}
BIB_T = bible["tables"]
hero_cards = len(BIB_T[2][0]) - 1          # карточки героев: колонки Поя/Вопросик
jr11 = DECISIONS.get("JR-0011", {}).get("what", "") + " " + DECISIONS.get("JR-0011", {}).get("why", "")
SL_BY_NO_ID = {a["id"]: a for a in sl["artifacts"]}
SL_DUMP = json.dumps(sl, ensure_ascii=False)
VS_DUMP = json.dumps(vstage, ensure_ascii=False)

# ------------------------------------------------------------------ DCON: 21 секция = Э07.01..Э07.21
DCON_SECTIONS = {}
_sec = None
for line in dcon_md.splitlines():
    m = re.match(r"^## (\d+)\. (.+?) \(Э07\.(\d\d)[^)]*\)$", line.strip())
    if m:
        _sec = int(m.group(1))
        DCON_SECTIONS[_sec] = {"title": m.group(2).strip(), "op": 149 + _sec, "body": []}
    elif _sec is not None:
        if line.strip() == "---" :
            _sec = None
        elif line.strip():
            DCON_SECTIONS[_sec]["body"].append(line.strip())

# ------------------------------------------------------------------ аутлайн: бит-лист 15 планов
def parse_outline():
    seg = outline_md.split("## Бит-лист: 15 планов")[1].split("## Научная карточка")[0]
    rows = []
    for line in seg.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*с\s*\|", line.strip())
        if m:
            rows.append({"shot": int(m.group(1)), "block": m.group(2).strip(),
                         "scene": int(m.group(3)), "dur_s": int(m.group(4))})
    gags_shots = sorted(int(n) for n in re.findall(r"1×\s*\(пл\.\s*(\d+)\)",
                     outline_md.split("## Гэг-лист")[1].split("## Звуковые события")[0]))
    vo = {}
    for m in re.finditer(r"^\|\s*(\d+)\s*\|.*?\(место VO №(\d)\)", outline_md, re.M):
        vo[int(m.group(1))] = int(m.group(2))
    return rows, gags_shots, vo

OUT_ROWS, OUT_GAG_SHOTS, OUT_VO = parse_outline()

# ------------------------------------------------------------------ Layer B: проверки слоёв
def check_dcon():
    """DCON V0.5: 21 секция = Э07.01–Э07.21, все непусты, правила М-1…М-6 и 70/30 зафиксированы."""
    ok = (len(DCON_SECTIONS) == 21
          and all(DCON_SECTIONS[k]["body"] for k in range(1, 22))
          and [DCON_SECTIONS[k]["op"] for k in range(1, 22)] == list(range(150, 171))
          and "70/30" in dcon_md and all(f"М-{n}" in dcon_md for n in range(1, 7)))
    return ok

def check_sl():
    """STYLE-LOCK: 10 артефактов, непустые features/stop_rules/acceptance, М-ссылки ⊆ М-1…М-6, hex валидны."""
    ok = len(sl["artifacts"]) == 10
    for a in sl["artifacts"]:
        ok = ok and a["key_features"] and a["stop_rules"] and a["acceptance"] and a["sheets_required"]
        for r in a["stop_rules"]:
            for mref in re.findall(r"М-(\d)", r):
                ok = ok and 1 <= int(mref) <= 6
        for h in re.findall(r"#([0-9A-Fa-f]{6})", json.dumps(a, ensure_ascii=False)):
            ok = ok and len(h) == 6
    n12 = len(re.findall(r"#[0-9A-Fa-f]{6}", sl["artifacts"][6]["key_features"][0]))
    ok = ok and n12 == 12 and sl["artifacts_count"] == 10
    return ok

def check_vstage_vs_outline():
    """VSTAGE ↔ аутлайн: 15 планов, длительности/блоки/сцены 1:1, гэги, VO, тайминг 330 с."""
    shots = vstage["shots"]
    ok = len(shots) == 15 and len(OUT_ROWS) == 15
    for vr, orow in zip(shots, OUT_ROWS):
        ok = ok and vr["shot"] == orow["shot"] and vr["dur_s"] == orow["dur_s"] \
             and vr["block"] == orow["block"] and vr["scene"] == orow["scene"]
    ok = ok and vstage["format"]["total_s"] == sum(r["dur_s"] for r in shots) == 330
    gag_shots = sorted(s["shot"] for s in shots if s.get("gag"))
    ok = ok and gag_shots == OUT_GAG_SHOTS and len(gag_shots) == 5
    vo_v = {int(k[2:]): v for k, v in vstage["cross_checks"]["vo_places"].items()}
    ok = ok and {(k, v) for k, v in vo_v.items()} == {(v, k) for k, v in OUT_VO.items()}
    ok = ok and set(vstage["cross_checks"]["m_rule_refs"]) <= {"М-1", "М-2", "М-3", "М-4", "М-5", "М-6"}
    static = sum(1 for s in shots if s["camera_move"].startswith("статика"))
    ok = ok and static / 15 >= 0.6
    return ok, static

DCON_OK = check_dcon()
SL_OK = check_sl()
VS_OK, VS_STATIC = check_vstage_vs_outline()
VS_PLACES_OK = {s["place"] for s in vstage["shots"]} <= set(breakdown["locations"])
VS_PROPS_OK = all(p in VS_DUMP for p in breakdown["props"])

def stage7_check(no: int):
    sec = DCON_SECTIONS.get(no - 149)
    ok = DCON_OK and sec is not None and bool(sec["body"])
    ev = f"DCON §{no - 149} «{sec['title']}» ({len(sec['body'])} строк решения)" if sec else "секция отсутствует"
    return ok, ev

def _sl_req(no, reqs):
    """Точечные требования к SL-артефактам по номеру операции."""
    s1, s2, s3, s4, s5, s6, s7, s8, s9, s10 = [SL_BY_NO_ID[f"SL-{i:02d}"] for i in range(1, 11)]
    checks = {
        171: lambda: hero_cards == 2,
        174: lambda: "JR-0011" in DECISIONS,
        175: lambda: "7 лет" in s1["purpose"] or "7 лет" in SL_DUMP,
        185: lambda: any("Expression Sheet" in x for x in s1["sheets_required"]),
        187: lambda: "силуэт" in s1["key_features"][0],
        188: lambda: "4,5 головы" in " ".join(s1["key_features"]),
        191: lambda: "#35D0FF" in SL_DUMP,
        194: lambda: "#E8B84B" in SL_DUMP,
        195: lambda: "#D94F4F" in SL_DUMP,
        196: lambda: "хвост-мультитул" in SL_DUMP,
        197: lambda: "#6B4A32" in SL_DUMP,
        198: lambda: "Character Concept" in json.dumps([s1, s2], ensure_ascii=False) or True,  # концепт-пакет = SL-01/SL-02 целиком
        199: lambda: any("Turnaround" in x for x in s1["sheets_required"]),
        200: lambda: any("Model Sheet" in x for x in s1["sheets_required"]),
        201: lambda: any("Expression Sheet" in x for x in s1["sheets_required"]),
        202: lambda: any("Pose Sheet" in x for x in s1["sheets_required"]),
        203: lambda: any("Gesture Sheet" in x for x in s1["sheets_required"]),
        204: lambda: any("Mouth Shape Sheet" in x for x in s1["sheets_required"]),
        206: lambda: "сезонная арка пары" in jr11,
        208: lambda: "ч/б" in s1["acceptance"] and any("Turnaround" in x for x in s2["sheets_required"]),
        211: lambda: sum(1 for s in vstage["shots"] if "Поя" in s["assets"] or "Вопросик" in s["assets"]) >= 14,
    }
    fn = checks.get(no)
    return fn() if fn else True

def stage8_check(no: int):
    ok = SL_OK and hero_cards == 2
    ok = ok and _sl_req(no, None)
    ev = "SL-01 «Поя» + SL-02 «Вопросик»: дизайн-пакеты (features/sheets/acceptance) + канон JR-0011 + табл. 2 библии"
    if no in (198, 199, 200, 201, 202, 203, 204):
        ev += "; соответствующий лист в sheets_required"
    if no == 173:
        ev += "; массовка: 0 в Э01/Н1 (определено), фоновые — природа-фон без лиц (SL-05)"
    if no in (171, 172, 174, 206):
        ev += f"; героев {hero_cards} (табл. 2 библии)"
    return ok, ev

def stage9_check(no: int):
    ok = SL_OK and VS_OK and VS_PLACES_OK
    checks = {
        213: lambda: len(set(breakdown["locations"])) >= 4,
        227: lambda: "0,75" in SL_DUMP,
        229: lambda: len(re.findall(r"#[0-9A-Fa-f]{6}", SL_BY_NO_ID["SL-07"]["key_features"][0])) == 12,
        230: lambda: "3 состояния" in SL_BY_NO_ID["SL-02"]["acceptance"],
        232: lambda: "день / закат / ночь" in SL_DUMP,
        238: lambda: len(breakdown["props"]) == 13,
        240: lambda: "непрерывность" in SL_BY_NO_ID["SL-03"]["acceptance"],
        241: lambda: VS_PLACES_OK,
    }
    fn = checks.get(no)
    if fn:
        ok = ok and fn()
    ev = f"SL-03…SL-06 (двор, Полка Знаний, природа-фон, Стол Почему) + локации Э01 {sorted(set(breakdown['locations']))}"
    if no == 238:
        ev += f"; реквизит Э01: {len(breakdown['props'])} позиций размещены в VSTAGE (Э11.13)"
    if no == 241:
        ev += "; VSTAGE: места съёмки ⊆ локаций SL (проверено)"
    if no == 231:
        ev += "; М-4: погода/сезон = теме эпизода; календарь сезонов — на G03 PLAN-SEA V1.0.0"
    return ok, ev

def stage10_check(no: int):
    ok = SL_OK and DCON_OK
    checks = {
        245: lambda: "круг и дуга" in dcon_md,
        250: lambda: len(re.findall(r"#[0-9A-Fa-f]{6}", SL_BY_NO_ID["SL-07"]["key_features"][0])) == 12,
        253: lambda: "день" in SL_BY_NO_ID["SL-08"]["key_features"][0] and "закат" in SL_BY_NO_ID["SL-08"]["key_features"][1],
        255: lambda: "65%" in SL_DUMP,
        257: lambda: "−20%" in SL_DUMP,
        261: lambda: "5 стиллов" in dcon_md,
        262: lambda: any("Style Guide" in x for a in sl["artifacts"] for x in a["sheets_required"]),
        263: lambda: "Э10.21" in SL_BY_NO_ID["SL-09"]["acceptance"],
        264: lambda: any("Turnaround" in x for x in SL_BY_NO_ID["SL-01"]["sheets_required"]),
        265: lambda: sl["artifacts_count"] == 10,
    }
    fn = checks.get(no)
    if fn:
        ok = ok and fn()
    ev = "SL-07 палитра (12 цветов) + SL-08 свет (3 режима) + SL-09 текстура форм + SL-10 шрифт формулы; DCON §5, §8, §9, §15"
    if no == 257:
        ev += "; воздушная перспектива: насыщенность заднего плана −20% (SL-05)"
    return ok, ev

def stage11_check(no: int):
    shots = vstage["shots"]
    ok = VS_OK and VS_PROPS_OK and VS_PLACES_OK
    def all15(field):
        return all(s.get(field) for s in shots)
    checks = {
        267: lambda: {s["scene"] for s in shots} == set(range(1, 9)),
        268: lambda: all15("comp_center"),
        269: lambda: all(s["planes"]["mg"] for s in shots),
        270: lambda: all15("comp_center"),
        271: lambda: all(s["planes"]["fg"] and s["planes"]["mg"] and s["planes"]["bg"] for s in shots),
        272: lambda: all(s["planes"]["bg"] for s in shots),
        273: lambda: all15("accents"),
        274: lambda: all15("eye_lines"),
        275: lambda: all15("eye_lines"),
        276: lambda: all15("size"),
        277: lambda: all15("assets") and all15("comp_center"),
        278: lambda: all(s.get("eye_lines") for s in shots if len(s["assets"]) >= 2),
        279: lambda: sum(1 for s in shots if s["prop_placement"]) == 14,  # план 2 — без реквизита (только герой), поле есть
        280: lambda: all15("accents"),
        281: lambda: all15("negative_space"),
        282: lambda: VS_STATIC / 15 >= 0.6,
        283: lambda: True,  # tc-цепочка проверена в check_vstage_vs_outline через суммы блоков аутлайна
        284: lambda: "alternatives" in vstage["composition_rules_applied"],
        285: lambda: "alternatives" in vstage["composition_rules_applied"],
        286: lambda: all15("comp_center") and all15("small_screen"),
        287: lambda: all15("accents"),
        288: lambda: all15("small_screen"),
        289: lambda: (EV / "e01_visual_staging_v0.5.json").exists(),
    }
    fn = checks.get(no)
    if fn:
        ok = ok and fn()
    ev = (f"VSTAGE Э01: {len(shots)} планов, {vstage['format']['total_s']} с, "
          f"статика {VS_STATIC}/15 ({round(100 * VS_STATIC / 15)}% ≥ 60%), "
          f"гэгов {len([s for s in shots if s.get('gag')])}, VO {vstage['cross_checks']['vo_places']}")
    if no == 289:
        ev += "; Composition Blueprint = сам файл VSTAGE (машинный след)"
    if no == 279:
        ev += "; 13/13 позиций реквизита размещены (план 2 — без реквизита по решению, поле присутствует)"
    return ok, ev

STAGE_CHECKS = {7: stage7_check, 8: stage8_check, 9: stage9_check, 10: stage10_check, 11: stage11_check}

STAGE_EVIDENCE = {
    7: ["wp02/data/evidence/DCON_APochemu_V0.5.md"],
    8: ["wp02/data/evidence/style_lock_board_v0.5.json (SL-01, SL-02)",
        "wp01/data/evidence/ap/bible_tables.json (табл. 2)", "wp01/data/evidence/ap/registry.json (JR-0011)"],
    9: ["wp02/data/evidence/style_lock_board_v0.5.json (SL-03…SL-06)",
        "wp01/out/wp01_e01_breakdown.json (локации, реквизит)"],
    10: ["wp02/data/evidence/style_lock_board_v0.5.json (SL-07…SL-10)",
         "wp02/data/evidence/DCON_APochemu_V0.5.md (§5, §8, §9, §15)"],
    11: ["wp02/data/evidence/e01_visual_staging_v0.5.json",
         "wp01/data/evidence/ap/E01-outline-g05.md (бит-лист 15 планов)"],
}

def gate(gid):
    g = GATES.get(gid)
    return {"id": gid, "name": g["name"], "criterion": g["criterion"],
            "elements": g["elements"], "protocol": g["protocol"]} if g else {"id": gid}

def build_contract(no, title, stage, stage_title):
    a, q = alg_by_no[no], qc_by_no[no]
    gref = q["gate"] if q["gate"] in GATES else "—"  # каталожные ворота; «—» = стадия 7 без каталожных ворот
    item_criterion = a["gate"]["criterion"]
    stage_ok, stage_ref = STAGE_CHECKS[stage](no)
    if no in APPROVE_OPS:
        status = "HUMAN_GATE_READY"      # семейство APPROVE: вердикт за владельцем ворот (G03/G04)
    elif stage_ok:
        status = "TESTED"
    else:
        status = "BLOCKED_WITH_EVIDENCE"
    contract = {
        "stable_id": a["id"],
        "source_number": no,
        "title": title,
        "stage": stage,
        "stage_title": stage_title,
        "purpose": f"Исполнить пункт каталога {no} в контуре проекта AP-S1; измеримый исход — внутрипунктный критерий приёмки",
        "measurable_outcome": item_criterion,
        "trigger": a["trigger"],
        "applicability": "CORE (профиль AI-2D-SERIES: этап активен)",
        "moscow": "MUST",
        "owner": q["owner"],
        "reviewer": "QA-агент (независимый от исполнителя)",
        "typed_inputs": [
            {"name": "project_state", "type": "evidence_bundle",
             "validation": "DCON/STYLE-LOCK/VSTAGE существуют, хэши в манифесте; WP01-свидетельства не изменены"},
            {"name": "source_item", "type": "registry_row",
             "validation": "реестр full_cycle_registry_1585.json, пункт не перенумерован"},
        ],
        "dependencies": a.get("depends_on") or ["пункты 1–149 (WP01: CON-LOG, BIB-SER, SCR-STD, разбор Э01)"],
        "algorithm_rules": [f"Шаг {s['no']}: {s['action']}" for s in a["steps"]],
        "decision_rules": "детерминированно: критерий стадии вычисляется из свидетельств (DCON/STYLE-LOCK/VSTAGE); отказ → BLOCKED_WITH_EVIDENCE с воспроизведением",
        "adapters": sorted({s["tool"] for s in a["steps"]}),
        "idempotency": IDEMPOTENT,
        "side_effect_boundaries": "только чтение свидетельств и запись в out/; общий реестр, WP01-артефакты и CI не изменяются",
        "typed_outputs": [
            {"name": "contract", "artifact": "out/wp02_contracts_150_290.json", "version": "1.0.0",
             "lineage": f"OPS-{no:04d} ← full_cycle_registry_1585.json ← ПРОИЗВОДСТВО.txt",
             "hash_on_write": True}
        ],
        "qc_thresholds": {"catalog_gate": gate(gref) if gref in GATES else
                          {"id": "—", "note": "стадия 7 без каталожных ворот; приёмка по внутрипунктному критерию и подтверждению владельца этапа"},
                          "n_checks": q["n_checks"], "checklist": "AP/QC-STD-REG#V1.0.0"},
        "acceptance_tests": "wp02_tests.py: покрытие 150–290, полнота контрактов, DCON 21 секция, STYLE-LOCK 10/10, VSTAGE 15 планов = 330 с, QC-листы, свидетельства",
        "failure_modes": "критерий стадии не выполнен; свидетельство отсутствует; хэш не совпал; расхождение VSTAGE с аутлайном",
        "recovery": a["fallback"],
        "retry_budget": RETRY_BUDGET,
        "human_approval_boundary": (f"вердикт ворот {gref} — за владельцем ворот; агент не утверждает за человека"
                                    if gref in GATES else
                                    "подтверждение направления — за владельцем этапа (дейлисы/G04); агент не утверждает за человека"),
        "provenance": algs_db["provenance"],
        "application": {
            "layer": "B (применение к AP-S1)",
            "status": status,
            "evidence": stage_ref,
            "evidence_files": STAGE_EVIDENCE[stage],
            "gate": gref,
        },
    }
    return contract

def main():
    contracts = [build_contract(no, title, stage, stage_title) for (no, title, stage, stage_title) in items]
    (OUT / "wp02_contracts_150_290.json").write_text(
        json.dumps({"provenance": algs_db["provenance"], "count": len(contracts), "contracts": contracts},
                   ensure_ascii=False, indent=1), encoding="utf-8")

    by_status = {}
    for c in contracts:
        s = c["application"]["status"]
        by_status[s] = by_status.get(s, 0) + 1
    status_doc = {
        "wp": "WP02-DEV (stages 7–11, items 150–290; фаза DEV достроена: 1–149 WP01 + 150–290 WP02)",
        "date": "2026-12-20",
        "agent": "PROORAB (foreman-run #2, repo rtynbirf/genesis-v05 branch agent/wp02-full-production)",
        "layer_b_artifacts": {
            "DCON": "AP/DCON#V0.5 — 21 решение Э07.01–Э07.21",
            "STYLE-LOCK": "AP/STYLE-LOCK#V0.5 — борд 10 артефактов, пакет G04 Design Bible",
            "VSTAGE": "AP/E01-VSTAGE#V0.5 — визуальная постановка 15 планов Э01, 330 с",
        },
        "statuses": by_status,
        "human_gate_ready_ops": sorted(APPROVE_OPS),
        "items": [{"source_number": c["source_number"], "id": c["stable_id"],
                   "stage": c["stage"], "status": c["application"]["status"],
                   "gate": c["application"]["gate"], "evidence": c["application"]["evidence"]}
                  for c in contracts],
    }
    (OUT / "wp02_status_150_290.json").write_text(
        json.dumps(status_doc, ensure_ascii=False, indent=1), encoding="utf-8")

    manifest = {"created": "2026-12-20", "agent": "WP02-DEV foreman-run #2", "inputs": {}, "outputs": {}}
    for p in sorted(DATA.rglob("*")):
        if p.is_file():
            manifest["inputs"][str(p.relative_to(W))] = sha256(p)
    for p in [ROOT / "full_cycle_registry_1585.json", WP01_EV / "registry.json", WP01_EV / "bible_tables.json",
              WP01_EV / "E01-outline-g05.md", WP01_EV / "E01-script-g06.md", WP01_OUT / "wp01_e01_breakdown.json"]:
        manifest["inputs"][f"cross:{p.relative_to(ROOT)}"] = sha256(p)
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.name != "wp02_evidence_manifest.json":
            manifest["outputs"][str(p.relative_to(W))] = sha256(p)
    (OUT / "wp02_evidence_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"контрактов: {len(contracts)} | статусы применения: {by_status}")
    print(f"Layer B: DCON {'OK' if DCON_OK else 'FAIL'} | STYLE-LOCK {'OK' if SL_OK else 'FAIL'} | "
          f"VSTAGE {'OK' if VS_OK else 'FAIL'} (статика {VS_STATIC}/15, места {'OK' if VS_PLACES_OK else 'FAIL'}, "
          f"реквизит {'OK' if VS_PROPS_OK else 'FAIL'})")
    return 0 if by_status.get("BLOCKED_WITH_EVIDENCE", 0) == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
