"""Stage 10 — art style development and style identity (243–266)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(243,"Определение стилистического направления.","style_direction","text"),
(244,"Определение характера линий.","line_character","text"),
(245,"Определение геометрии форм.","shape_geometry","text"),
(246,"Определение степени детализации.","detail_level","mapping"),
(247,"Определение характера поверхностей.","surface_character","mapping"),
(248,"Определение принципов текстурирования.","texturing_principles","list"),
(249,"Определение принципов стилизации материалов.","material_stylization","mapping"),
(250,"Определение палитры основных цветов.","primary_palette","palette"),
(251,"Определение палитры дополнительных цветов.","secondary_palette","palette"),
(252,"Определение цветовой символики.","color_symbolism","mapping"),
(253,"Определение принципов освещения.","lighting_principles","mapping"),
(254,"Определение контраста.","contrast","mapping"),
(255,"Определение характера теней.","shadow_character","mapping"),
(256,"Определение глубины изображения.","image_depth","mapping"),
(257,"Определение воздушной перспективы.","aerial_perspective","mapping"),
(258,"Определение визуального языка эмоций.","emotion_visual_language","mapping"),
(259,"Определение визуального языка комедии.","comedy_visual_language","mapping"),
(260,"Определение визуального языка драматических моментов.","drama_visual_language","mapping"),
(261,"Создание Style Frames для разных ситуаций.","style_frames","artifact_list"),
(262,"Создание Style Guide.","style_guide","artifact"),
(263,"Проверка единства стиля между персонажами и окружением.","cross_domain_style_review","review"),
(264,"Проверка устойчивости стиля при различных ракурсах и освещении.","view_lighting_robustness_review","review"),
(265,"Создание Style Identity Package.","style_identity_package","identity"),
(266,"Утверждение художественного стиля.","approval","approval"),
]
@dataclass(frozen=True)
class StyleIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _valid(kind,v):
    if kind=="text": return _text(v)
    if kind=="mapping": return isinstance(v,Mapping) and bool(v) and all(_text(k) and (_text(x) or isinstance(x,(list,Mapping))) for k,x in v.items())
    if kind=="list": return isinstance(v,list) and bool(v) and all(_text(x) for x in v)
    if kind=="palette": return isinstance(v,list) and bool(v) and all(isinstance(x,Mapping) and _text(x.get("name")) and _text(x.get("value")) and _text(x.get("usage")) for x in v)
    if kind=="artifact_list": return isinstance(v,list) and bool(v) and all(_artifact(x) for x in v)
    if kind=="artifact": return _artifact(v)
    if kind=="review": return isinstance(v,Mapping) and v.get("result") in ("pass","revise","fail") and _text(v.get("reviewer")) and _text(v.get("notes"))
    if kind=="identity": return isinstance(v,Mapping) and _text(v.get("package_id")) and isinstance(v.get("immutable_rules"),list) and bool(v["immutable_rules"]) and isinstance(v.get("allowed_variations"),list)
    if kind=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(kind)

def validate_style_inputs(payload:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in payload: issues.append(StyleIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,payload[f]): issues.append(StyleIssue(n,f,"INVALID",f"Invalid style input for source item {n}: {title}"))
    for field in ("cross_domain_style_review","view_lighting_robustness_review"):
        v=payload.get(field)
        if isinstance(v,Mapping) and v.get("result")!="pass":
            n=next(n for n,_,f,_ in CONTRACTS if f==field)
            issues.append(StyleIssue(n,field,"REVIEW_NOT_PASSED","Style review must pass before approval"))
    approval=payload.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        if not _valid("artifact_list",payload.get("style_frames")) or not _valid("artifact",payload.get("style_guide")) or not _valid("identity",payload.get("style_identity_package")):
            issues.append(StyleIssue(266,"approval","APPROVAL_WITHOUT_STYLE_DELIVERABLES","Style Frames, Style Guide and Style Identity Package are required"))
        for field in ("cross_domain_style_review","view_lighting_robustness_review"):
            if not isinstance(payload.get(field),Mapping) or payload[field].get("result")!="pass":
                issues.append(StyleIssue(266,"approval","APPROVAL_WITH_FAILED_REVIEWS",f"{field} must pass"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_style_package(payload:Mapping[str,Any],*,environment_package_sha256:str,character_package_sha256:str):
    issues=validate_style_inputs(payload)
    for field,value in (("environment_package_sha256",environment_package_sha256),("character_package_sha256",character_package_sha256)):
        if not _text(value) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value.lower()):
            issues.append(StyleIssue(266,field,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence is required"))
    approval=payload.get("approval",{})
    approved=isinstance(approval,Mapping) and approval.get("approved") is True
    body={"artifact_type":"GENESIS_STYLE_IDENTITY_PACKAGE","schema_version":"1.0.0","source_items":[n for n,*_ in CONTRACTS],"upstream":{"stage_08_character_package_sha256":character_package_sha256,"stage_09_environment_package_sha256":environment_package_sha256},"payload":dict(payload),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_VISUAL_PRODUCTION" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
