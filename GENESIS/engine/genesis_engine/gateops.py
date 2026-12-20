# -*- coding: utf-8 -*-
"""GENESIS ENGINE v3 — связка «ворота изделий G0–G7 ↔ операции каталога» (INT #178).

Задача v1.1 (граница v2.0.0 README): связать ворота живого конвейера «А ПОЧЕМУ?»
с операциями базы алгоритмов — честно, без подделки выравнивания.

ТЗ §5 фиксирует: производственный конвейер изделия — домен-адаптер, не
универсальный движок. Поэтому связка НИКОГДА не «повышает» статусы ворот —
она отвечает на два вопроса:
  1. какие операции каталога питают каждое изделие-ворота (по семьям, РШ-029);
  2. какова готовность этих операций (APPROVED/LOCKED) против заявленного
     PASS ворот изделия — дельта фиксируется как честная пометка
     DOMAIN_ADAPTER_PASS, а не подделывается.

Планировщик использует таблицу для вставки ворот в план (gates_in_plan).
"""
from __future__ import annotations

import json
import pathlib

from .core import Registry, SATISFYING, REPO_ROOT

PIPELINE_PATH = REPO_ROOT / "GENESIS" / "production" / "apo-chemu" / "PRODUCTION_PIPELINE.json"

# РШ-029 (версия 1 гипотезы связки; правка только новым решением, append-only):
# ворота изделия → семьи операций каталога, чьи выходы питают эти ворота
GATE_FEEDING_FAMILIES: dict[str, tuple[str, ...]] = {
    "G0": ("RESEARCH", "DATA"),                       # научная идея, проверка фактов
    "G1": ("RESEARCH", "QC"),                         # безопасность, контроль рисков
    "G2": ("STORY",),                                 # сценарий
    "G3": ("ART", "ANIM", "APPROVE"),                 # режиссура: канон, модельные листы, утверждение
    "G4": ("AUDIO",),                                 # звук
    "G5": ("LAYOUT", "ANIM", "EDIT"),                 # аниматик
    "G6": ("MODEL", "RIG", "TEXTURE", "LAYOUT", "ANIM", "RENDER", "COMP"),
    "G7": ("PUBLISH", "LEGAL", "MANAGE"),             # релиз
}

GATE_ORDER = ["G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7"]


def feeding_ops(reg: Registry, gate_id: str) -> list[str]:
    """Операции каталога, питающие ворота изделия (по семьям РШ-029)."""
    fams = GATE_FEEDING_FAMILIES.get(gate_id, ())
    return sorted((o.id for o in reg.ops.values() if o.family in fams),
                  key=lambda x: reg.get(x).global_no)


def gate_binding(reg: Registry) -> dict:
    """Полная таблица связки: на каждое изделие-ворота — операции, готовность,
    человеческие ворота (машина их не подписывает)."""
    out: dict[str, dict] = {}
    for gid in GATE_ORDER:
        ops = feeding_ops(reg, gid)
        passed = [o for o in ops if reg.get(o).status in SATISFYING]
        human = [o for o in ops if reg.get(o).is_human_gate]
        out[gid] = {
            "feeding_ops": len(ops),
            "approved": len(passed),
            "readiness": round(len(passed) / len(ops), 4) if ops else 0.0,
            "human_gate_ops": len(human),
        }
    return out


def ops_to_gates_by_family(reg: Registry, oid: str) -> list[str]:
    """Обратная карта по семье операции (корректная версия)."""
    fam = reg.get(oid).family
    return [g for g, fams in GATE_FEEDING_FAMILIES.items() if fam in fams]


def product_gate_alignment(reg: Registry, pipeline_path: pathlib.Path = PIPELINE_PATH) -> dict:
    """Честная сверка «заявлено в конвейере vs готовность питающих операций».

    Конвейер — домен-адаптер: его PASS легален только со своими
    доказательствами (файлы, sign-off). Отсутствие готовности каталога НЕ
    отменяет PASS (у адаптера свои доказательства), но фиксируется как
    DOMAIN_ADAPTER_DELTA — материал для INT #178, не фальсификация.
    """
    pipe = json.loads(pathlib.Path(pipeline_path).read_text(encoding="utf-8"))
    products = []
    for pid, prod in pipe.get("products", {}).items():
        gates = []
        for gid in GATE_ORDER:
            g = prod.get("gates", {}).get(gid)
            if not g:
                continue
            bind = gate_binding(reg)[gid]
            declared = g.get("status")
            delta = "OK" if declared == "PASS" and bind["readiness"] > 0 else (
                "DOMAIN_ADAPTER_DELTA" if declared == "PASS" else "OPEN")
            gates.append({
                "gate": gid, "declared": declared,
                "feeding_ops": bind["feeding_ops"],
                "catalog_approved": bind["approved"],
                "readiness": bind["readiness"],
                "human_gate_ops": bind["human_gate_ops"],
                "alignment": delta,
            })
        products.append({"product": pid, "gates": gates})
    return {
        "schema": "gateops-alignment",
        "rule": "РШ-029: PASS изделий — домен-адаптер со своими доказательствами; "
                "готовность каталога фиксируется отдельно, подделка запрещена",
        "products": products,
    }
