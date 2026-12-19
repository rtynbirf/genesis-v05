"""Stage 11 — composition and visual staging (source items 267–290)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(267,"Анализ каждой сцены с точки зрения композиции.","scene_composition_analysis","scene_map"),
(268,"Определение главного визуального объекта.","primary_visual_subject","scene_map"),
(269,"Определение второстепенных визуальных объектов.","secondary_visual_subjects","scene_map"),
(270,"Определение композиционного центра.","compositional_center","scene_map"),
(271,"Определение переднего, среднего и заднего планов.","image_planes","scene_map"),
(272,"Определение глубины пространства.","spatial_depth","scene_map"),
(273,"Определение баланса изображения.","image_balance","scene_map"),
(274,"Определение визуальных направлений.","visual_directions","scene_map"),
(275,"Определение линий движения взгляда.","eye_flow_lines","scene_map"),
(276,"Определение масштаба персонажей в кадре.","character_frame_scale","scene_map"),
(277,"Определение расположения персонажей.","character_placement","scene_map"),
(278,"Определение визуального взаимодействия персонажей.","character_visual_interaction","scene_map"),
(279,"Определение расположения реквизита.","prop_placement","scene_map"),
(280,"Определение композиционных акцентов.","compositional_accents","scene_map"),
(281,"Определение негативного пространства.","negative_space","scene_map"),
(282,"Определение визуального ритма.","visual_rhythm","scene_map"),
(283,"Определение композиционных переходов.","composition_transitions","scene_map"),
(284,"Разработка альтернативных вариантов композиции.","composition_alternatives","alternatives"),
(285,"Сравнение вариантов.","alternative_comparison","comparison"),
(286,"Проверка читаемости действия.","action_readability_review","review"),
(287,"Проверка визуальной выразительности.","visual_expressiveness_review","review"),
(288,"Проверка композиции на малом экране.","small_screen_review","review"),
(289,"Создание Composition Blueprint.","composition_blueprint","artifact"),
(290,"Утверждение композиции.","approval","approval"),
]
@dataclass(frozen=True)
class CompositionIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _valid(kind,v):
    if kind=="scene_map":
        return isinstance(v,Mapping) and bool(v) and all(_text(k) and ( _text(x) or isinstance(x,(Mapping,list))) for k,x in v.items())
    if kind=="alternatives":
        return isinstance(v,Mapping) and bool(v) and all(_text(k) and isinstance(x,Mapping) and _text(x.get("description")) for k,x in v.items())
    if kind=="comparison":
        return isinstance(v,Mapping) and _text(v.get("selected_option_id")) and isinstance(v.get("scores"),Mapping) and bool(v["scores"]) and all(_text(k) and isinstance(x,(int,float)) and not isinstance(x,bool) and 0<=x<=10 for k,x in v["scores"].items()) and v["selected_option_id"] in v["scores"] and _text(v.get("rationale"))
    if kind=="review":
        return isinstance(v,Mapping) and v.get("result") in ("pass","revise","fail") and _text(v.get("reviewer")) and _text(v.get("notes"))
    if kind=="artifact": return _artifact(v)
    if kind=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(kind)

def validate_composition_inputs(payload:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in payload: issues.append(CompositionIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,payload[f]): issues.append(CompositionIssue(n,f,"INVALID",f"Invalid composition input for source item {n}: {title}"))
    scenes=payload.get("scene_composition_analysis")
    scene_ids=set(scenes) if isinstance(scenes,Mapping) else set()
    for n,_,f,_ in CONTRACTS:
        value=payload.get(f)
        if f in ("primary_visual_subject","secondary_visual_subjects","compositional_center","image_planes","spatial_depth","image_balance","visual_directions","eye_flow_lines","character_frame_scale","character_placement","character_visual_interaction","prop_placement","compositional_accents","negative_space","visual_rhythm","composition_transitions") and isinstance(value,Mapping) and set(value)!=scene_ids:
            issues.append(CompositionIssue(n,f,"SCENE_COVERAGE_MISMATCH","Every analyzed scene must have this composition field"))
    alts=payload.get("composition_alternatives")
    comparison=payload.get("alternative_comparison")
    if isinstance(alts,Mapping) and isinstance(comparison,Mapping) and comparison.get("selected_option_id") not in alts:
        issues.append(CompositionIssue(285,"alternative_comparison","UNKNOWN_SELECTED_OPTION","Selected composition must exist in alternatives"))
    for f in ("action_readability_review","visual_expressiveness_review","small_screen_review"):
        v=payload.get(f)
        if isinstance(v,Mapping) and v.get("result")!="pass":
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(CompositionIssue(n,f,"REVIEW_NOT_PASSED","All composition reviews must pass"))
    approval=payload.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        if not _valid("artifact",payload.get("composition_blueprint")):
            issues.append(CompositionIssue(290,"approval","BLUEPRINT_REQUIRED","Approved composition requires a Composition Blueprint"))
        for f in ("action_readability_review","visual_expressiveness_review","small_screen_review"):
            if not isinstance(payload.get(f),Mapping) or payload[f].get("result")!="pass":
                issues.append(CompositionIssue(290,"approval","APPROVAL_WITH_FAILED_REVIEWS",f"{f} must pass"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_composition_package(payload:Mapping[str,Any],*,style_package_sha256:str,environment_package_sha256:str,script_package_sha256:str):
    issues=validate_composition_inputs(payload)
    for f,v in (("style_package_sha256",style_package_sha256),("environment_package_sha256",environment_package_sha256),("script_package_sha256",script_package_sha256)):
        if not _text(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()):
            issues.append(CompositionIssue(290,f,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence is required"))
    approved=isinstance(payload.get("approval"),Mapping) and payload["approval"].get("approved") is True
    body={"artifact_type":"GENESIS_COMPOSITION_BLUEPRINT_PACKAGE","schema_version":"1.0.0","source_items":list(range(267,291)),"upstream":{"stage_05_script_package_sha256":script_package_sha256,"stage_09_environment_package_sha256":environment_package_sha256,"stage_10_style_package_sha256":style_package_sha256},"payload":dict(payload),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_CAMERA_DESIGN" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
