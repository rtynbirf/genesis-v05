"""GENESIS DEV-DSROE-006: distribution strategy and release gate validator."""
from __future__ import annotations

CHANNELS = {"CINEMA","BROADCAST_TV","SVOD","AVOD","TVOD","VIDEO_PLATFORM","SOCIAL","FESTIVAL","EDUCATIONAL_LICENSE","DIRECT","PHYSICAL","OTHER"}
PRIORITIES = {"PRIMARY","SECONDARY","EXPERIMENTAL","EXCLUDED"}
RIGHTS_FIELDS = {"underlying_ip","script","artwork","music","voice_performance","third_party_assets","ai_tool_terms"}
RIGHTS = {"CLEARED","PENDING","BLOCKED","NOT_APPLICABLE","UNKNOWN"}
COMPLIANCE = {"APPROVED","REVIEW_REQUIRED","NOT_APPLICABLE","UNKNOWN"}


def norm(value):
    return str(value or "UNKNOWN").strip().upper().replace("-", "_").replace(" ", "_")


def validate_distribution_plan(plan: dict) -> dict:
    if not isinstance(plan, dict):
        raise TypeError("plan must be a dictionary")
    channels = plan.get("channels", [])
    if not isinstance(channels, list):
        raise TypeError("channels must be a list")
    errors, warnings, normalized, primary, ids = [], [], [], [], set()
    for i, channel in enumerate(channels):
        if not isinstance(channel, dict):
            errors.append(f"channels[{i}] must be an object")
            continue
        cid = str(channel.get("channel_id", "")).strip()
        if not cid:
            errors.append(f"channels[{i}] missing channel_id")
        if cid in ids:
            errors.append(f"duplicate channel_id: {cid}")
        ids.add(cid)
        kind, priority = norm(channel.get("type")), norm(channel.get("priority"))
        if kind not in CHANNELS:
            errors.append(f"{cid}: invalid channel type")
        if priority not in PRIORITIES:
            errors.append(f"{cid}: invalid priority")
        if priority == "PRIMARY":
            primary.append(cid)
        for key in ("territory","release_window","business_model","owner","rationale",
                    "delivery_profile_ref","policy_checked_at","policy_source"):
            if not str(channel.get(key, "")).strip():
                warnings.append(f"{cid}: missing {key}")
        rights = channel.get("rights", {})
        if not isinstance(rights, dict):
            errors.append(f"{cid}: rights must be an object")
            rights = {}
        for field in RIGHTS_FIELDS:
            status = norm(rights.get(field))
            if status not in RIGHTS:
                errors.append(f"{cid}: invalid rights status for {field}")
            elif status in {"PENDING","BLOCKED","UNKNOWN"}:
                errors.append(f"{cid}: rights not cleared for {field} ({status})")
        child = norm(channel.get("child_directed_compliance"))
        if child not in COMPLIANCE:
            errors.append(f"{cid}: invalid child-directed compliance status")
        elif child == "REVIEW_REQUIRED":
            errors.append(f"{cid}: child-directed compliance review required")
        elif child == "UNKNOWN":
            warnings.append(f"{cid}: child-directed compliance unknown")
        ai = norm(channel.get("ai_disclosure_decision"))
        if ai not in {"DISCLOSE","NOT_REQUIRED_WITH_RATIONALE","REVIEW_REQUIRED","UNKNOWN"}:
            errors.append(f"{cid}: invalid AI disclosure decision")
        elif ai in {"REVIEW_REQUIRED","UNKNOWN"}:
            warnings.append(f"{cid}: AI disclosure requires review")
        if channel.get("policy_current") is not True:
            warnings.append(f"{cid}: current platform policy not verified")
        if channel.get("delivery_qc_passed") is not True:
            warnings.append(f"{cid}: delivery QC not passed")
        if channel.get("human_release_approval") is not True:
            errors.append(f"{cid}: human release approval missing")
        normalized.append({**channel,"type":kind,"priority":priority})
    if not channels:
        warnings.append("no distribution channels defined")
    if len(primary) != 1:
        errors.append(f"exactly one PRIMARY distribution channel required; found {len(primary)}")
    status = "BLOCKED" if errors else ("NEEDS_RESEARCH" if warnings else "READY_FOR_APPROVAL")
    return {"engine_id":"DEV-DSROE-006","engine_version":"1.0.0",
            "channels":normalized,"primary_channel_ids":primary,
            "errors":errors,"warnings":warnings,"status":status,
            "requires_human_approval":True}
