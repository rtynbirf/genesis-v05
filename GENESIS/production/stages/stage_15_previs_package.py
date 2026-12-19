"""Stage 15 — 2D/3D previs package (source items 367–382)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(367,"Создание грубой трёхмерной или двухмерной модели сцен.","scene_blockouts","artifact_map"),
(368,"Размещение временных персонажей.","temp_characters","shot_map"),
(369,"Размещение временного реквизита.","temp_props","shot_map"),
(370,"Размещение временного окружения.","temp_environments","shot_map"),
(371,"Создание предварительных камер.","previs_cameras","shot_map"),
(372,"Проверка ракурсов.","angle_review","review"),
(373,"Проверка масштаба пространства.","spatial_scale_review","review"),
(374,"Проверка траекторий движения.","motion_path_review","review"),
(375,"Проверка взаимодействий персонажей.","character_interaction_review","review"),
(376,"Проверка движения камеры.","camera_motion_review","review"),
(377,"Проверка сложных постановочных решений.","complex_staging_review","review"),
(378,"Проверка переходов между шотами.","shot_transition_review","review"),
(379,"Создание предварительных анимационных блоков.","animation_blockouts","artifact_map"),
(380,"Проверка пространственной непрерывности.","spatial_continuity_review","review"),
(381,"Создание Previs Package.","previs_package","artifact"),
(382,"Утверждение предварительной визуализации.","approval","approval"),
]
@dataclass(frozen=True)
class PrevisIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _valid(k,v):
    if k=="artifact": return _artifact(v)
    if k=="artifact_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and _artifact(y) for x,y in v.items())
    if k=="shot_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and ( _text(y) or isinstance(y,(Mapping,list))) for x,y in v.items())
    if k=="review": return isinstance(v,Mapping) and v.get("result") in ("pass","revise","fail") and _text(v.get("reviewer")) and _text(v.get("notes"))
    if k=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(k)

def validate_previs_inputs(p:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in p: issues.append(PrevisIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,p[f]): issues.append(PrevisIssue(n,f,"INVALID",f"Invalid previs input for source item {n}: {title}"))
    cams=p.get("previs_cameras")
    shot_ids=set(cams) if isinstance(cams,Mapping) else set()
    for f in ("temp_characters","temp_props","temp_environments","animation_blockouts"):
        v=p.get(f)
        if isinstance(v,Mapping) and set(v)!=shot_ids:
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(PrevisIssue(n,f,"SHOT_COVERAGE_MISMATCH","Temporary scene elements and animation blockouts must cover all previs shots"))
    for f in ("angle_review","spatial_scale_review","motion_path_review","character_interaction_review","camera_motion_review","complex_staging_review","shot_transition_review","spatial_continuity_review"):
        v=p.get(f)
        if isinstance(v,Mapping) and v.get("result")!="pass":
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(PrevisIssue(n,f,"REVIEW_NOT_PASSED","Previs review must pass"))
    approval=p.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        for f in ("angle_review","spatial_scale_review","motion_path_review","character_interaction_review","camera_motion_review","complex_staging_review","shot_transition_review","spatial_continuity_review"):
            if not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass":
                issues.append(PrevisIssue(382,"approval","APPROVAL_WITH_FAILED_REVIEWS",f"{f} must pass"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_previs_package(p:Mapping[str,Any],*,animatic_package_sha256:str,camera_package_sha256:str,character_package_sha256:str,environment_package_sha256:str):
    issues=validate_previs_inputs(p)
    for f,v in (("animatic_package_sha256",animatic_package_sha256),("camera_package_sha256",camera_package_sha256),("character_package_sha256",character_package_sha256),("environment_package_sha256",environment_package_sha256)):
        if not _text(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()):
            issues.append(PrevisIssue(382,f,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence required"))
    approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
    body={"artifact_type":"GENESIS_PREVIS_PACKAGE","schema_version":"1.0.0","source_items":list(range(367,383)),"upstream":{"stage_08_character_package_sha256":character_package_sha256,"stage_09_environment_package_sha256":environment_package_sha256,"stage_12_camera_package_sha256":camera_package_sha256,"stage_14_animatic_package_sha256":animatic_package_sha256},"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_ASSET_PRODUCTION" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
