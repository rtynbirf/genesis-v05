"""GEN-PROD-046: validate resource-specific license terms and production obligations."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID="GEN-PROD-046"
RESOURCE_TYPES={"image","photograph","illustration","music","sound_recording","font","3d_model","texture","video","software","dataset","other"}
LICENSE_FAMILIES={"cc0","cc_by","cc_by_sa","cc_by_nc","cc_by_nc_sa","cc_by_nd","cc_by_nc_nd","mit","apache_2","gpl","ofl","commercial","custom","public_domain","unknown"}
USES={"research","internal","production","adaptation","distribution","commercial_distribution","broadcast","web_publication"}
BLOCKED={"unknown","revoked","expired","not_granted"}
def _s(v): return isinstance(v,str) and bool(v.strip())
def _index(rows,label,errors):
    if not isinstance(rows,list): errors.append(f"{label} must be a list"); return {}
    out={}
    for i,x in enumerate(rows):
        if not isinstance(x,dict): errors.append(f"{label}[{i}] must be an object"); continue
        k=x.get("id")
        if not _s(k): errors.append(f"{label}[{i}].id is required")
        elif k in out: errors.append(f"duplicate {label} id: {k}")
        else: out[k]=x
    return out
def compile_license_register(data:dict[str,Any])->dict[str,Any]:
    errors=[]; warnings=[]
    if not isinstance(data,dict): data={}; errors.append("brief must be an object")
    pid=data.get("project_id")
    if not _s(pid): errors.append("project_id is required")
    team=data.get("team_member_ids")
    if not isinstance(team,list) or not team or any(not _s(x) for x in team):
        errors.append("team_member_ids must be a non-empty string list"); team=[]
    resources=_index(data.get("resources"),"resources",errors)
    licenses=_index(data.get("licenses"),"licenses",errors)
    for lid,l in licenses.items():
        for f in ("resource_id","license_family","license_name","license_version","license_url","licensor","status","verified_by","verified_on","evidence_reference","limitations"):
            if not _s(l.get(f)): errors.append(f"license {lid}: {f} is required")
        if l.get("resource_id") not in resources: errors.append(f"license {lid}: unknown resource_id")
        if l.get("license_family") not in LICENSE_FAMILIES: errors.append(f"license {lid}: invalid license_family")
        if l.get("status") not in {"granted","unknown","revoked","expired","not_granted","conditional"}: errors.append(f"license {lid}: invalid status")
        if l.get("verified_by") not in team: errors.append(f"license {lid}: verifier must belong to team")
        if _s(l.get("license_url")) and not l["license_url"].startswith(("https://","http://")): errors.append(f"license {lid}: license_url must be http(s)")
        for f in ("attribution_required","modification_allowed","commercial_use_allowed","redistribution_allowed"):
            if not isinstance(l.get(f),bool): errors.append(f"license {lid}: {f} must be boolean")
        permitted=l.get("permitted_uses")
        if not isinstance(permitted,list) or not permitted or any(x not in USES for x in permitted): errors.append(f"license {lid}: permitted_uses must contain allowed use values")
        obligations=l.get("obligations",[])
        if not isinstance(obligations,list) or any(not _s(x) for x in obligations): errors.append(f"license {lid}: obligations must be a string list")
        if l.get("attribution_required") is True and not _s(l.get("attribution_text")): errors.append(f"license {lid}: attribution_text required")
        if l.get("status") in BLOCKED: warnings.append(f"license {lid}: license is not usable")
    for rid,r in resources.items():
        for f in ("resource_type","title","creator","source_url","intended_use","license_ids","owner_or_supplier","limitations"):
            if not _s(r.get(f)) and f!="license_ids": errors.append(f"resource {rid}: {f} is required")
        if r.get("resource_type") not in RESOURCE_TYPES: errors.append(f"resource {rid}: invalid resource_type")
        if r.get("intended_use") not in USES: errors.append(f"resource {rid}: invalid intended_use")
        if _s(r.get("source_url")) and not r["source_url"].startswith(("https://","http://")): errors.append(f"resource {rid}: source_url must be http(s)")
        refs=r.get("license_ids")
        if not isinstance(refs,list) or not refs: errors.append(f"resource {rid}: at least one license_id is required"); refs=[]
        matches=[]
        for ref in refs:
            if ref not in licenses: errors.append(f"resource {rid}: unknown license_id {ref}")
            elif licenses[ref].get("resource_id")!=rid: errors.append(f"resource {rid}: license {ref} belongs to another resource")
            else: matches.append(licenses[ref])
        for lic in matches:
            if lic.get("status") not in {"granted","conditional"}: errors.append(f"resource {rid}: license {lic.get('id')} is not active")
            if r.get("intended_use") not in (lic.get("permitted_uses") or []): errors.append(f"resource {rid}: intended_use not permitted by license {lic.get('id')}")
            if r.get("intended_use") in {"adaptation"} and lic.get("modification_allowed") is not True: errors.append(f"resource {rid}: adaptation prohibited by license {lic.get('id')}")
            if r.get("intended_use") in {"commercial_distribution","broadcast","web_publication","production"} and lic.get("commercial_use_allowed") is not True and r.get("commercial_context") is True: errors.append(f"resource {rid}: commercial use prohibited by license {lic.get('id')}")
            if r.get("distribution_required") is True and lic.get("redistribution_allowed") is not True: errors.append(f"resource {rid}: redistribution prohibited by license {lic.get('id')}")
            if lic.get("attribution_required") is True and not _s(r.get("attribution_placement")): errors.append(f"resource {rid}: attribution placement is required")
            if lic.get("status")=="conditional" and not obligations: errors.append(f"license {lic.get('id')}: conditional license requires documented obligations")
    decision=data.get("decision",{})
    if not isinstance(decision,dict): decision={}; errors.append("decision must be an object")
    complete=bool(resources) and not errors
    approved=decision.get("approved") is True and decision.get("approved_by") in team and _s(decision.get("decision_ref"))
    status="NEEDS_INPUT" if errors or not resources else "LOCKED" if complete and approved else "READY_FOR_APPROVAL" if complete and decision.get("requested") is True else "OPEN_ANALYSIS"
    result={"item_id":ITEM_ID,"project_id":pid,"resources":[resources[k] for k in sorted(resources)],"licenses":[licenses[k] for k in sorted(licenses)],"status":status,"decision":decision,"errors":errors,"warnings":warnings,"counts":{"resources":len(resources),"licenses":len(licenses)}}
    result["license_register_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return result
def compile_dossier(data): return compile_license_register(data)
