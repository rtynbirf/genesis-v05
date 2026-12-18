#!/usr/bin/env python3
"""Validate AAPS production-practice integration references and safety boundaries."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ROOT / "AAPS/architecture/PRODUCTION_PRACTICE_INTEGRATION_v0.1.0.md"
REQUIRED = [
"AAPS/README.md","AAPS/architecture/ecosystem_capability_reuse_map.v0.1.0.json",
"AAPS/architecture/production_dependency_graph.v0.1.0.json","AAPS/architecture/quality_capability_coverage.v0.1.0.json",
"AAPS/integrations/commons_taskgraph_adapter.py","AAPS/integrations/genesis/read_only_adapter.py",
"AAPS/integrations/singulyar_intent_adapter.py","GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json",
"GENESIS/production/apo-chemu/PRODUCTION_VALIDATOR.py",
"AAPS/research/PROD-024_production_intelligence_autonomous_pipeline_orchestration.md"]
def validate():
    errors=[]
    if not CONTRACT.is_file(): return ["integration contract is missing"]
    text=CONTRACT.read_text(encoding="utf-8")
    for rel in REQUIRED:
        if not (ROOT/rel).is_file(): errors.append(f"missing referenced source: {rel}")
        if f"`{rel}`" not in text: errors.append(f"contract does not cite required source: {rel}")
    for phrase in ("Fail closed","Approval is immutable","Reuse before build","Technical PASS is not artistic or editorial signoff"):
        if phrase not in text: errors.append(f"missing safety invariant: {phrase}")
    if "does **not** claim that all external execution backends are connected" not in text:
        errors.append("missing explicit runtime-readiness limitation")
    return errors
if __name__=="__main__":
    problems=validate()
    if problems:
        print("\n".join(f"FAIL: {p}" for p in problems)); sys.exit(1)
    print("PASS: production practice map, source references and fail-closed boundaries validated")
