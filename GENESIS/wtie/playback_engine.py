"""Playback Environment Adaptation Engine (PEAE), GENESIS DEV-PEAE-005."""
from __future__ import annotations

CLASSES = {"CINEMA","TV","DESKTOP","LAPTOP","TABLET","PHONE","WEB_PLAYER",
           "STREAMING_DEVICE","VR_XR","SPECIALIZED","UNKNOWN"}
PRIORITIES = {"PRIMARY","SECONDARY","OPTIONAL"}
EVIDENCE = {"OBSERVED","SOURCED","HYPOTHESIS","UNKNOWN"}
ACCESS = {"captions","transcripts","audio_description","subtitle_safe_areas",
          "reduced_motion","localization"}
CAPABILITIES = {"resolution","hdr","color","codec","frame_rate","network",
                "audio","interaction","orientation","player"}


def _norm(value):
    return str(value or "UNKNOWN").strip().upper().replace("-", "_").replace(" ", "_")


def validate_playback_profile(profile: dict) -> dict:
    if not isinstance(profile, dict):
        raise TypeError("profile must be a dictionary")
    environments = profile.get("environments", [])
    if not isinstance(environments, list):
        raise TypeError("environments must be a list")
    errors, warnings, normalized = [], [], []
    ids, primary = set(), []
    for i, env in enumerate(environments):
        if not isinstance(env, dict):
            errors.append(f"environments[{i}] must be an object")
            continue
        eid = str(env.get("environment_id", "")).strip()
        if not eid:
            errors.append(f"environments[{i}] missing environment_id")
        elif eid in ids:
            errors.append(f"duplicate environment_id: {eid}")
        ids.add(eid)
        cls, priority = _norm(env.get("class")), _norm(env.get("importance"))
        if cls not in CLASSES:
            errors.append(f"{eid}: invalid playback class {cls}")
        if priority not in PRIORITIES:
            errors.append(f"{eid}: invalid importance {priority}")
        if priority == "PRIMARY":
            primary.append(eid)
        caps = env.get("capabilities", {})
        if not isinstance(caps, dict):
            errors.append(f"{eid}: capabilities must be an object")
            caps = {}
        unknown = [key for key in CAPABILITIES if key not in caps or
                   _norm(caps.get(key)) == "UNKNOWN"]
        if unknown:
            warnings.append(f"{eid}: capabilities unknown: {sorted(unknown)}")
        access = env.get("accessibility", [])
        if not isinstance(access, list):
            errors.append(f"{eid}: accessibility must be a list")
            access = []
        invalid_access = set(access) - ACCESS
        if invalid_access:
            errors.append(f"{eid}: invalid accessibility items {sorted(invalid_access)}")
        evidence = _norm(env.get("evidence_type"))
        if evidence not in EVIDENCE:
            errors.append(f"{eid}: invalid evidence_type")
        elif evidence in {"HYPOTHESIS", "UNKNOWN"}:
            warnings.append(f"{eid}: environment profile needs evidence")
        if not str(env.get("rationale", "")).strip():
            warnings.append(f"{eid}: missing rationale")
        normalized.append({**env, "class": cls, "importance": priority,
                           "evidence_type": evidence})
    if not environments:
        warnings.append("no playback environments defined")
    if len(primary) != 1:
        errors.append(f"exactly one PRIMARY playback environment required; found {len(primary)}")
    if profile.get("distribution_format") is not None:
        warnings.append("distribution_format belongs to item 6; do not treat it as a playback platform")
    status = "NEEDS_HUMAN_REVIEW" if errors else (
        "NEEDS_RESEARCH" if warnings else "READY_FOR_APPROVAL")
    return {"engine_id":"DEV-PEAE-005","engine_version":"1.0.0",
            "environments":normalized,"primary_environment_ids":primary,
            "errors":errors,"warnings":warnings,"status":status,
            "requires_human_approval":True}
