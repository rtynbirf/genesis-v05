"""GEN-PROD-045: compile evidence-backed copyright ownership and permission decisions."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID="GEN-PROD-045"
RIGHTS_STATUS={"confirmed_owned","permission_granted","public_domain_verified","pending","restricted","unknown"}
USES={"production","publication","internal_reference","research_only"}
ASSET_TYPES={"text","image","illustration","photograph","video","audio","music_composition","sound_recording","font","3d_model","software","dataset","other"}
EVIDENCE_TYPES={"assignment","written_permission","public_domain_record","creator_declaration","contract","correspondence","registry_record","other"}
CLEARED={"confirmed_owned","permission_granted","public_domain_verified"}

def _str(v: Any) -> bool:
    return isinstance(v,str) and bool(v.strip())

def _records(v: Any, label: str, errors: list[str]) -> dict[str,dict]:
    if not isinstance(v,list):
        errors.append(f"{label} must be a list"); return {}
    out={}
    for i,r in enumerate(v):
        if not isinstance(r,dict):
            errors.append(f"{label}[{i}] must be an object"); continue
        rid=r.get("id")
        if not _str(rid): errors.append(f"{label}[{i}].id is required")
        elif rid in out: errors.append(f"duplicate {label} id: {rid}")
        else: out[rid]=r
    return out

def compile_copyright_clearance(data: dict[str,Any]) -> dict[str,Any]:
    errors=[]; warnings=[]
    if not isinstance(data,dict): data={}; errors.append("brief must be an object")
    project_id=data.get("project_id")
    if not _str(project_id): errors.append("project_id is required")
    team=data.get("team_member_ids")
    if not isinstance(team,list) or not team or any(not _str(x) for x in team):
        errors.append("team_member_ids must be a non-empty string list"); team=[]
    if len(team)!=len(set(team)): errors.append("team_member_ids must be unique")
    materials=_records(data.get("materials"),"materials",errors)
    evidence=_records(data.get("rights_evidence"),"rights_evidence",errors)
    for eid,e in evidence.items():
        for f in ("material_id","evidence_type","reference","issuer_or_source","checked_by","checked_on","limitations"):
            if not _str(e.get(f)): errors.append(f"rights evidence {eid}: {f} is required")
        if e.get("evidence_type") not in EVIDENCE_TYPES: errors.append(f"rights evidence {eid}: invalid evidence_type")
        if e.get("material_id") not in materials: errors.append(f"rights evidence {eid}: unknown material_id")
        if e.get("checked_by") not in team: errors.append(f"rights evidence {eid}: checker must belong to team")
    for mid,m in materials.items():
        for f in ("asset_type","title","creator","source_url","rights_holder","rights_status","intended_use","reviewer_id","limitations"):
            if not _str(m.get(f)): errors.append(f"material {mid}: {f} is required")
        if m.get("asset_type") not in ASSET_TYPES: errors.append(f"material {mid}: invalid asset_type")
        if m.get("rights_status") not in RIGHTS_STATUS: errors.append(f"material {mid}: invalid rights_status")
        if m.get("intended_use") not in USES: errors.append(f"material {mid}: invalid intended_use")
        if _str(m.get("source_url")) and not m["source_url"].startswith(("https://","http://")):
            errors.append(f"material {mid}: source_url must be http(s)")
        if m.get("reviewer_id") not in team: errors.append(f"material {mid}: reviewer must belong to team")
        uses=m.get("permitted_uses")
        if not isinstance(uses,list) or not uses or any(x not in USES for x in uses):
            errors.append(f"material {mid}: permitted_uses must contain allowed use values")
            uses=[]
        if m.get("intended_use") not in uses:
            errors.append(f"material {mid}: intended_use is not in permitted_uses")
        refs=m.get("evidence_ids")
        if not isinstance(refs,list) or not refs:
            errors.append(f"material {mid}: at least one evidence_id is required")
        else:
            for ref in refs:
                if ref not in evidence: errors.append(f"material {mid}: unknown evidence_id {ref}")
                elif evidence[ref].get("material_id")!=mid: errors.append(f"material {mid}: evidence {ref} belongs to another material")
        if m.get("rights_status") in CLEARED and not refs:
            errors.append(f"material {mid}: cleared status requires evidence")
        if m.get("intended_use") in {"production","publication"}:
            if m.get("rights_status") not in CLEARED:
                errors.append(f"material {mid}: unresolved rights block production/publication")
            if m.get("intended_use") not in uses:
                errors.append(f"material {mid}: intended use not expressly permitted")
        if m.get("modification_allowed") not in {True,False}:
            errors.append(f"material {mid}: modification_allowed must be boolean")
        if m.get("commercial_use_allowed") not in {True,False}:
            errors.append(f"material {mid}: commercial_use_allowed must be boolean")
        if m.get("territories") is not None and (not isinstance(m["territories"],list) or not m["territories"]):
            errors.append(f"material {mid}: territories must be a non-empty list when supplied")
        if m.get("expiry_date") and not _str(m.get("expiry_date")):
            errors.append(f"material {mid}: expiry_date must be a non-empty date string")
        if m.get("rights_status") in {"unknown","pending","restricted"}:
            warnings.append(f"material {mid}: rights unresolved or restricted")
        if m.get("commercial_use_allowed") is False and m.get("intended_use") in {"production","publication"}:
            warnings.append(f"material {mid}: commercial use is not authorized")
    decision=data.get("decision",{})
    if not isinstance(decision,dict): decision={}; errors.append("decision must be an object")
    complete=bool(materials) and not errors and all(m.get("rights_status") in CLEARED for m in materials.values())
    approved=decision.get("approved") is True and _str(decision.get("approved_by")) and decision.get("approved_by") in team and _str(decision.get("decision_ref"))
    status="NEEDS_INPUT" if errors or not materials else "LOCKED" if complete and approved else "READY_FOR_APPROVAL" if complete and decision.get("requested") is True else "OPEN_ANALYSIS"
    result={"item_id":ITEM_ID,"project_id":project_id,"materials":[materials[k] for k in sorted(materials)],"rights_evidence":[evidence[k] for k in sorted(evidence)],"status":status,"decision":decision,"errors":errors,"warnings":warnings,"counts":{"materials":len(materials),"rights_evidence":len(evidence)}}
    canonical=json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    result["copyright_clearance_sha256"]=hashlib.sha256(canonical).hexdigest()
    return result

def compile_dossier(data: dict[str,Any]) -> dict[str,Any]:
    return compile_copyright_clearance(data)
