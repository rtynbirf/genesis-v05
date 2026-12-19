"""GENESIS Emergence Narrative Engine (ENE): validate causal transformation nodes."""
VERBS = ["ВОЗНИКАТЬ","РАЗЛИЧАТЬСЯ","ВЗАИМОДЕЙСТВОВАТЬ","ИЗМЕНЯТЬСЯ","ПОВТОРЯТЬСЯ","ОБНАРУЖИВАТЬ_ЗАКОНОМЕРНОСТЬ","УПОРЯДОЧИВАТЬ","ПРОВЕРЯТЬ","ОБОБЩАТЬ","ПЕРЕДАВАТЬ","ПЕРЕСТРАИВАТЬ","ПОРОЖДАТЬ_НОВОЕ"]
REQUIRED = ("initial_conditions", "trigger_or_difference", "interaction", "state_transition", "observable_consequence", "evidence")
EVIDENCE = {"OBSERVED", "SOURCED", "HYPOTHESIS", "UNKNOWN"}

def validate_transformation(node):
    if not isinstance(node, dict):
        raise TypeError("transformation must be an object")
    errors, warnings = [], []
    missing = [k for k in REQUIRED if node.get(k) in (None, "", [], {})]
    if missing:
        errors.append("missing causal fields: " + ", ".join(missing))
    verbs = node.get("verbs", [])
    if not isinstance(verbs, list) or not verbs:
        errors.append("verbs must be a non-empty list")
        verbs = []
    unknown = sorted(set(verbs) - set(VERBS))
    if unknown:
        errors.append("unknown verbs: " + ", ".join(unknown))
    evidence = node.get("evidence", [])
    if not isinstance(evidence, list):
        errors.append("evidence must be a list")
        evidence = []
    for i, item in enumerate(evidence):
        if not isinstance(item, dict) or item.get("status") not in EVIDENCE:
            errors.append(f"evidence[{i}] has invalid shape/status")
        elif item["status"] in {"OBSERVED", "SOURCED"} and not item.get("reference"):
            errors.append(f"evidence[{i}] requires reference")
    alternatives = node.get("alternatives", [])
    if not isinstance(alternatives, list):
        errors.append("alternatives must be a list")
    elif len(alternatives) > 1 and not node.get("comparison_basis"):
        warnings.append("parallel alternatives preserved; comparison basis pending")
    if node.get("static_description_only") is True:
        errors.append("static description alone is not an emergence narrative")
    if node.get("claims_causality") is True and not any(
        isinstance(e, dict) and e.get("status") in {"OBSERVED", "SOURCED"} for e in evidence
    ):
        errors.append("causal claim requires observed or sourced evidence")
    return {"engine_id":"GENESIS-ENE-001","engine_version":"0.1.0",
            "status":"VALID" if not errors else "NEEDS_REWORK",
            "errors":errors,"warnings":warnings,"requires_human_review":True}

def stage_lens(overlay, source_number):
    if not isinstance(source_number, int) or isinstance(source_number, bool) or not 1 <= source_number <= 1585:
        raise ValueError("source_number must be an integer in [1, 1585]")
    for row in overlay.get("stage_crosswalk", []):
        if row["first_position"] <= source_number <= row["last_position"]:
            return row
    cross = overlay.get("cross_cutting", {})
    if cross.get("first_position", 1561) <= source_number <= cross.get("last_position", 1585):
        return cross
    raise ValueError(f"no semantic lens for source position {source_number}")
