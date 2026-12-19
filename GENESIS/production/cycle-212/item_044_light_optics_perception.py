"""GEN-PROD-044: compile source-linked lighting, optics and visual-perception records."""
from __future__ import annotations
import hashlib, json
from typing import Any

SCHEMA_VERSION = "1.0.0"
LIGHT_TYPES = {"sun","sky","area","point","spot","emissive","ambient","environment","other"}
OPTICAL_EFFECTS = {"reflection","refraction","transmission","scattering","absorption","diffraction","polarization","caustics","glare","bloom","haze","dispersion","interference","other"}
EVIDENCE_TYPES = {"measured","observed","documented","modeled","inferred","hypothesis","unknown"}
CONFIDENCE = {"low","medium","high"}
RIGHTS = {"cleared","public_domain","licensed","permission_pending","unknown","restricted"}
PERMITTED_USE = {"internal_research","production","publication","reference_only"}

def _text(v: Any) -> bool:
    return isinstance(v,str) and bool(v.strip())

def _records(value: Any, label: str, errors: list[str]) -> dict[str,dict]:
    if not isinstance(value,list):
        errors.append(f"{label} must be a list"); return {}
    out={}
    for i,r in enumerate(value):
        if not isinstance(r,dict):
            errors.append(f"{label}[{i}] must be an object"); continue
        rid=r.get("id")
        if not _text(rid): errors.append(f"{label}[{i}].id is required")
        elif rid in out: errors.append(f"duplicate {label} id: {rid}")
        else: out[rid]=r
    return out

def _source(s: dict, errors: list[str]) -> None:
    sid=s.get("id","?")
    for f in ("title","creator","url","published_date","accessed_date","reviewer_id","limitations"):
        if not _text(s.get(f)): errors.append(f"source {sid}: {f} is required")
    if _text(s.get("url")) and not s["url"].startswith(("https://","http://")):
        errors.append(f"source {sid}: url must be http(s)")
    if s.get("rights_status") not in RIGHTS: errors.append(f"source {sid}: invalid rights_status")
    uses=s.get("permitted_use")
    if not isinstance(uses,list) or not uses or any(x not in PERMITTED_USE for x in uses):
        errors.append(f"source {sid}: permitted_use must contain allowed use values")

def _evidence(r: dict, label: str, sources: dict, errors: list[str]) -> None:
    rid=r.get("id","?")
    if r.get("evidence_type") not in EVIDENCE_TYPES: errors.append(f"{label} {rid}: invalid evidence_type")
    if r.get("confidence") not in CONFIDENCE: errors.append(f"{label} {rid}: invalid confidence")
    refs=r.get("source_ids")
    if not isinstance(refs,list) or not refs: errors.append(f"{label} {rid}: at least one source_id is required")
    else:
        for ref in refs:
            if ref not in sources: errors.append(f"{label} {rid}: unknown source_id {ref}")
            elif r.get("intended_use","internal_research")=="production":
                s=sources[ref]
                if s.get("rights_status") not in {"cleared","public_domain","licensed"} or "production" not in s.get("permitted_use",[]):
                    errors.append(f"{label} {rid}: source {ref} is not cleared for production")
    if r.get("evidence_type") in {"hypothesis","unknown"} and r.get("confidence")=="high":
        errors.append(f"{label} {rid}: hypothesis/unknown cannot have high confidence")
    if not _text(r.get("limitations")): errors.append(f"{label} {rid}: limitations are required")
    if r.get("intended_use","internal_research") not in PERMITTED_USE: errors.append(f"{label} {rid}: invalid intended_use")

def compile_light_optics_perception(payload: dict[str,Any]) -> dict[str,Any]:
    errors=[]; warnings=[]
    if not isinstance(payload,dict): payload={}; errors.append("payload must be an object")
    project_id=payload.get("project_id")
    if not _text(project_id): errors.append("project_id is required")
    sources=_records(payload.get("sources"),"sources",errors)
    setups=_records(payload.get("lighting_setups"),"lighting_setups",errors)
    observations=_records(payload.get("optical_observations"),"optical_observations",errors)
    profiles=_records(payload.get("perception_profiles"),"perception_profiles",errors)
    for s in sources.values(): _source(s,errors)
    for rid,r in setups.items():
        if r.get("light_type") not in LIGHT_TYPES: errors.append(f"lighting setup {rid}: invalid light_type")
        for f in ("position_or_direction","color_representation","intensity_representation","size_representation","falloff_description","shadow_behavior","environment_or_medium","camera_context","target_surfaces","visual_goals","coordinate_system","units","color_space"):
            v=r.get(f)
            if not (_text(v) or isinstance(v,list) and v): errors.append(f"lighting setup {rid}: {f} is required")
        _evidence(r,"lighting setup",sources,errors)
    for rid,r in observations.items():
        if r.get("effect") not in OPTICAL_EFFECTS: errors.append(f"optical observation {rid}: invalid effect")
        for f in ("medium","incident_conditions","observed_response","measurement_or_visual_basis"):
            if not _text(r.get(f)): errors.append(f"optical observation {rid}: {f} is required")
        _evidence(r,"optical observation",sources,errors)
    for rid,r in profiles.items():
        for f in ("adaptation_context","contrast_context","luminance_range_representation","exposure_representation","white_balance","display_assumptions","color_appearance_notes","color_space"):
            if not _text(r.get(f)): errors.append(f"perception profile {rid}: {f} is required")
        refs=r.get("related_setup_ids")
        if not isinstance(refs,list): errors.append(f"perception profile {rid}: related_setup_ids must be a list")
        else:
            for ref in refs:
                if ref not in setups: errors.append(f"perception profile {rid}: unknown lighting setup {ref}")
        _evidence(r,"perception profile",sources,errors)
    if not setups: warnings.append("no lighting setups supplied")
    if not observations: warnings.append("no optical observations supplied")
    if not profiles: warnings.append("no perception profiles supplied")
    if any(s.get("rights_status") in {"unknown","permission_pending","restricted"} for s in sources.values()):
        warnings.append("one or more sources have unresolved or restricted rights")
    warnings.extend(["declared lighting values are not physically measured or independently calibrated","perceptual appearance depends on observer, adaptation, display and viewing conditions"])
    approval=payload.get("approval",{})
    if not isinstance(approval,dict): approval={}; errors.append("approval must be an object")
    approved=approval.get("approved") is True and _text(approval.get("reviewer_id")) and _text(approval.get("decision_ref"))
    status="NEEDS_INPUT" if errors else "LOCKED" if approved else "READY_FOR_APPROVAL" if setups and observations and profiles and approval.get("requested") is True else "OPEN_ANALYSIS"
    result={"schema_version":SCHEMA_VERSION,"project_id":project_id,"sources":list(sources.values()),"lighting_setups":list(setups.values()),"optical_observations":list(observations.values()),"perception_profiles":list(profiles.values()),"status":status,"approval":approval,"errors":errors,"warnings":warnings}
    raw=json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    result["sha256"]=hashlib.sha256(raw).hexdigest()
    result["counts"]={"sources":len(sources),"lighting_setups":len(setups),"optical_observations":len(observations),"perception_profiles":len(profiles)}
    return result

def compile_dossier(payload: dict[str,Any]) -> dict[str,Any]:
    return compile_light_optics_perception(payload)
