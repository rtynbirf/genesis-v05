"""Validate the GENESIS emergence process registry against the canonical AAPS cycle registry."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "GENESIS/registry/genesis_process_registry.v1.0.json"
AAPS_REGISTRY = ROOT / "AAPS/registry/authored_cycle_contract_registry.v1.0.0.json"
EXPECTED_VERBS = {
    "emerge", "differentiate", "interact", "transform", "repeat",
    "detect_pattern", "order", "verify", "generalize", "transmit",
    "restructure", "generate_new",
}

def validate(data, expected_cycle_ids=None):
    errors = []
    if data.get("schema_version") != "1.0.0":
        errors.append("schema_version must be 1.0.0")
    if data.get("kind") != "genesis_emergence_process_registry":
        errors.append("wrong registry kind")
    if data.get("production_enabled") is not False:
        errors.append("production must remain disabled until end-to-end evidence exists")
    semantics = data.get("semantics", {})
    if semantics.get("verbs_are") != "non-linear capabilities and narrative operations, not mandatory chronological stages.":
        errors.append("verbs must be non-linear capabilities, not mandatory stages")
    if semantics.get("event_causality") != "append-only and acyclic":
        errors.append("event causality must be append-only and acyclic")
    verbs = data.get("verbs", [])
    ids = [v.get("id") for v in verbs if isinstance(v, dict)]
    names = [v.get("verb") for v in verbs if isinstance(v, dict)]
    if len(verbs) != 12 or len(ids) != len(set(ids)) or len(names) != len(set(names)):
        errors.append("exactly 12 unique verb IDs and names are required")
    if set(names) != EXPECTED_VERBS:
        errors.append("canonical twelve-verb set mismatch")
    bindings = data.get("cycle_bindings", [])
    cycle_ids = [b.get("cycle_id") for b in bindings if isinstance(b, dict)]
    if len(cycle_ids) != len(set(cycle_ids)):
        errors.append("duplicate cycle binding")
    if expected_cycle_ids is not None and set(cycle_ids) != set(expected_cycle_ids):
        errors.append("cycle bindings must match canonical AAPS registry exactly")
    for binding in bindings:
        if not binding.get("verbs") or not set(binding["verbs"]).issubset(EXPECTED_VERBS):
            errors.append(f"{binding.get('cycle_id')}: empty or unknown verb binding")
    if not data.get("doctrine_path") or not data.get("scenario_grammar_path"):
        errors.append("doctrine and scenario grammar paths are required")
    return errors

def main():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    aaps = json.loads(AAPS_REGISTRY.read_text(encoding="utf-8"))
    errors = validate(data, [cycle["id"] for cycle in aaps["cycles"]])
    if errors:
        raise SystemExit("\n".join(errors))
    print("GENESIS emergence registry: PASS")

if __name__ == "__main__":
    main()
