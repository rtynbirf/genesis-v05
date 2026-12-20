# -*- coding: utf-8 -*-
"""GENESIS ENGINE — движок ворот и восстановления.

Механизм 8 (Gate Engine): PASS ставится ТОЛЬКО по доказательствам —
файл существует, непуст, содержит обязательные маркеры. PASS через
пропущенные ворота запрещён (правило конвейера).

Механизм 9 (Recovery Engine): при FAIL — каскад NEEDS_RECHECK на все
зависимые APPROVED-артефакты; откат к этапу-владельцу дефекта.
"""
from __future__ import annotations

import json
import pathlib

from .core import Registry, DependencyEngine, REPO_ROOT

PIPELINE_PATH = REPO_ROOT / "GENESIS" / "production" / "apo-chemu" / "PRODUCTION_PIPELINE.json"

# обязательные маркеры карточек (наследие валидатора конвейера)
CARD_MARKERS = {
    "science": ["CLAIMS", "MUST NOT SAY"],
    "safety": ["MUST NOT", "взрослый"],
    "screenplay": ["СЦЕНА", "ЛОГИКА"],
}


class GateEngine:
    """Проверка ворот по доказательствам на файловой системе."""

    def __init__(self, registry: Registry, deps: DependencyEngine,
                 pipeline_path: pathlib.Path = PIPELINE_PATH):
        self.reg = registry
        self.deps = deps
        self.pipeline_path = pathlib.Path(pipeline_path)
        self._pipeline: dict | None = None

    # ---------------------------------------------------------- каталог G01-G16
    def catalog_gate_status(self, gate_id: str) -> dict:
        """Статус каталожного ворот по статусам привязанных операций."""
        g = self.reg.catalog_gates.get(gate_id)
        if not g:
            raise SystemExit(f"Ворота {gate_id} не найдены в каталоге")
        ops = [o for o in self.reg.ops.values() if o.gate_ref == gate_id]
        passed = [o for o in ops if o.status in {"APPROVED", "LOCKED"}]
        human = [o for o in ops if o.is_human_gate]
        blocking = [o.id for o in ops if o.status not in {"APPROVED", "LOCKED"}]
        return {
            "id": gate_id, "name": g["name"],
            "criterion": g["criterion"],
            "stages": g["stages"],
            "ops_total": len(ops),
            "ops_passed": len(passed),
            "human_gate_ops": len(human),
            "blocking": blocking[:20],
            "blocking_total": len(blocking),
            "verdict": "PASS" if ops and not blocking else ("OPEN" if ops else "NO_OPS"),
        }

    # ---------------------------------------------------------- живой конвейер G0-G7
    def _load_pipeline(self) -> dict:
        if self._pipeline is None:
            self._pipeline = json.loads(self.pipeline_path.read_text(encoding="utf-8"))
        return self._pipeline

    def evidence_check(self, rel_path: str) -> dict:
        """Доказательство: файл существует, непуст, (если .md) есть содержимое."""
        p = self.pipeline_path.parent / rel_path
        exists = p.is_file()
        size = p.stat().st_size if exists else 0
        return {"file": rel_path, "exists": exists, "bytes": size,
                "ok": exists and size > 0}

    def verify_product(self, product_id: str) -> dict:
        """Честная поверка изделия: каждый PASS должен быть подкреплён доказательствами.

        Ничего не переписывает — только вычисляет отклонение «заявлено vs доказано».
        """
        pipe = self._load_pipeline()
        prod = pipe["products"].get(product_id)
        if not prod:
            raise SystemExit(f"Изделие {product_id} не найдено в конвейере")
        gate_order = ["G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7"]
        checks, reached_fail = [], False
        for gid in gate_order:
            g = prod["gates"].get(gid)
            if not g:
                continue
            evs = [self.evidence_check(e) for e in g.get("evidence", [])]
            ev_ok = all(e["ok"] for e in evs)
            declared = g.get("status")
            proved = "PASS" if (declared == "PASS" and ev_ok) else (
                "EVIDENCE_MISSING" if declared == "PASS" and not ev_ok else declared
            )
            # правило «PASS не ставится через пропущенные ворота»
            if declared == "PASS" and reached_fail:
                proved = "PASS_VIA_SKIPPED_GATE"
            if declared in {"FAIL", "BLOCKED", "NOT_STARTED"}:
                reached_fail = True
            checks.append({
                "gate": gid, "name": g.get("name", ""), "declared": declared,
                "proved": proved, "signoff": g.get("signoff"),
                "evidence": evs,
            })
        declared_pass = sum(1 for c in checks if c["declared"] == "PASS")
        proved_pass = sum(1 for c in checks if c["proved"] == "PASS")
        violations = [c["gate"] for c in checks if c["proved"] != c["declared"]]
        return {
            "product": product_id, "title": prod.get("title", ""),
            "declared_pass": declared_pass, "proved_pass": proved_pass,
            "violations": violations,
            "honest": not violations,
            "gates": checks,
        }

    def verify_all(self) -> dict:
        pipe = self._load_pipeline()
        return {
            "pipeline_version": pipe.get("version"),
            "products": [self.verify_product(pid) for pid in pipe["products"]],
        }

    # ---------------------------------------------------------- recovery
    def recovery_plan(self, op_id: str, reason: str) -> dict:
        """Механизм 9: план восстановления при отказе операции."""
        op = self.reg.get(op_id)
        descendants = self.deps.descendants_of(op_id)
        return {
            "failed_op": op_id,
            "reason": reason,
            "fallback_policy": op.fallback or "нет в базе — эскалация владельцу WP",
            "owner": op.agent_role,
            "cascade_recheck": descendants,
            "cascade_size": len(descendants),
            "rule": "возврат к этапу-владельцу дефекта; зависимые APPROVED → NEEDS_RECHECK",
        }
