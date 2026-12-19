"""Stage 12 — camera and cinematography design (source items 291–316)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(291,"Определение визуальной точки зрения.","point_of_view","shot_map"),
(292,"Выбор типа виртуальной камеры.","virtual_camera_type","shot_map"),
(293,"Определение положения камеры.","camera_position","shot_map"),
(294,"Определение высоты камеры.","camera_height","shot_map"),
(295,"Определение угла съёмки.","camera_angle","shot_map"),
(296,"Определение фокусного расстояния.","focal_length","shot_map"),
(297,"Определение поля зрения.","field_of_view","shot_map"),
(298,"Определение перспективы.","perspective","shot_map"),
(299,"Определение глубины резкости.","depth_of_field","shot_map"),
(300,"Определение дистанции до объекта.","subject_distance","shot_map"),
(301,"Определение крупности плана.","shot_size","shot_map"),
(302,"Определение типа кадрирования.","framing_type","shot_map"),
(303,"Разработка движения камеры.","camera_motion","shot_map"),
(304,"Определение панорамирования.","pan","shot_map"),
(305,"Определение наклона камеры.","tilt","shot_map"),
(306,"Определение движения по траектории.","camera_path","shot_map"),
(307,"Определение приближения и удаления.","dolly_zoom","shot_map"),
(308,"Определение сопровождения персонажа.","character_tracking","shot_map"),
(309,"Определение статичных кадров.","static_shots","shot_map"),
(310,"Определение переходов камеры.","camera_transitions","shot_map"),
(311,"Проверка оси действия.","action_axis_review","review"),
(312,"Проверка экранных направлений.","screen_direction_review","review"),
(313,"Проверка непрерывности движения камеры.","camera_motion_continuity_review","review"),
(314,"Проверка отсутствия случайных скачков.","jump_cut_review","review"),
(315,"Создание Camera Package.","camera_package","artifact"),
(316,"Утверждение операторской концепции.","approval","approval"),
]
@dataclass(frozen=True)
class CameraIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _valid(kind,v):
    if kind=="shot_map": return isinstance(v,Mapping) and bool(v) and all(_text(k) and (_text(x) or isinstance(x,(Mapping,list))) for k,x in v.items())
    if kind=="review": return isinstance(v,Mapping) and v.get("result") in ("pass","revise","fail") and _text(v.get("reviewer")) and _text(v.get("notes"))
    if kind=="artifact": return _artifact(v)
    if kind=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(kind)

def validate_camera_inputs(payload:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in payload: issues.append(CameraIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,payload[f]): issues.append(CameraIssue(n,f,"INVALID",f"Invalid camera input for source item {n}: {title}"))
    base=payload.get("point_of_view")
    shot_ids=set(base) if isinstance(base,Mapping) else set()
    for n,_,f,k in CONTRACTS:
        value=payload.get(f)
        if k=="shot_map" and isinstance(value,Mapping) and set(value)!=shot_ids:
            issues.append(CameraIssue(n,f,"SHOT_COVERAGE_MISMATCH","Every camera-design field must cover the same shot IDs"))
    for f in ("action_axis_review","screen_direction_review","camera_motion_continuity_review","jump_cut_review"):
        v=payload.get(f)
        if isinstance(v,Mapping) and v.get("result")!="pass":
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(CameraIssue(n,f,"REVIEW_NOT_PASSED","All camera continuity reviews must pass"))
    approval=payload.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        if not _valid("artifact",payload.get("camera_package")):
            issues.append(CameraIssue(316,"approval","CAMERA_PACKAGE_REQUIRED","Camera Package required before approval"))
        for f in ("action_axis_review","screen_direction_review","camera_motion_continuity_review","jump_cut_review"):
            if not isinstance(payload.get(f),Mapping) or payload[f].get("result")!="pass":
                issues.append(CameraIssue(316,"approval","APPROVAL_WITH_FAILED_REVIEWS",f"{f} must pass"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_camera_package(payload:Mapping[str,Any],*,composition_package_sha256:str,script_package_sha256:str):
    issues=validate_camera_inputs(payload)
    for f,v in (("composition_package_sha256",composition_package_sha256),("script_package_sha256",script_package_sha256)):
        if not _text(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()):
            issues.append(CameraIssue(316,f,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence is required"))
    approved=isinstance(payload.get("approval"),Mapping) and payload["approval"].get("approved") is True
    body={"artifact_type":"GENESIS_CAMERA_PACKAGE","schema_version":"1.0.0","source_items":list(range(291,317)),"upstream":{"stage_05_script_package_sha256":script_package_sha256,"stage_11_composition_package_sha256":composition_package_sha256},"payload":dict(payload),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_STORYBOARD" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
