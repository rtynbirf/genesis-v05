"""Stage 09 — environments, locations and props (source items 213–242)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib, json
from typing import Any, Mapping

CONTRACTS = [
(213,"Составление перечня локаций.","locations","location_list"),
(214,"Определение географии мира.","world_geography","text"),
(215,"Определение пространственной логики.","spatial_logic","text"),
(216,"Разработка архитектуры.","architecture","design_map"),
(217,"Разработка природного окружения.","natural_environments","design_map"),
(218,"Разработка интерьеров.","interiors","design_map"),
(219,"Разработка экстерьеров.","exteriors","design_map"),
(220,"Разработка ландшафтов.","landscapes","design_map"),
(221,"Разработка растительности.","vegetation","design_map"),
(222,"Разработка объектов окружения.","environment_objects","design_map"),
(223,"Разработка транспорта.","transport","design_map"),
(224,"Разработка мебели.","furniture","design_map"),
(225,"Разработка предметов быта.","household_props","design_map"),
(226,"Разработка интерактивного реквизита.","interactive_props","design_map"),
(227,"Определение масштаба объектов.","object_scales","design_map"),
(228,"Определение материалов.","materials","design_map"),
(229,"Определение цветовых решений.","color_solutions","design_map"),
(230,"Определение состояния объектов.","object_states","design_map"),
(231,"Определение погодных условий.","weather_conditions","design_map"),
(232,"Определение времени суток.","times_of_day","design_map"),
(233,"Разработка сезонных особенностей.","seasonal_features","design_map"),
(234,"Разработка атмосферных условий.","atmospheric_conditions","design_map"),
(235,"Создание Environment Concept Art.","environment_concept_art","artifact_map"),
(236,"Создание Location Design Sheets.","location_design_sheets","artifact_map"),
(237,"Создание Environment Turnarounds.","environment_turnarounds","artifact_map"),
(238,"Создание Prop Design Sheets.","prop_design_sheets","artifact_map"),
(239,"Создание Environment Bible.","environment_bible","artifact"),
(240,"Проверка пространственной непрерывности.","spatial_continuity_review","review"),
(241,"Проверка пригодности локаций для постановки сцен.","staging_suitability_review","review"),
(242,"Утверждение окружения и реквизита.","approval","approval"),
]
@dataclass(frozen=True)
class EnvironmentIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v):
    return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _valid(kind,v):
    if kind=="text": return _text(v)
    if kind=="location_list":
        return isinstance(v,list) and bool(v) and all(isinstance(x,Mapping) and _text(x.get("location_id")) and _text(x.get("name")) and _text(x.get("location_type")) for x in v)
    if kind=="design_map":
        return isinstance(v,Mapping) and bool(v) and all(_text(k) and (_text(x) or isinstance(x,(list,Mapping))) for k,x in v.items())
    if kind=="artifact_map": return isinstance(v,Mapping) and bool(v) and all(_text(k) and _artifact(x) for k,x in v.items())
    if kind=="artifact": return _artifact(v)
    if kind=="review":
        return isinstance(v,Mapping) and bool(v) and all(_text(k) and isinstance(x,Mapping) and x.get("result") in ("pass","revise","fail") and _text(x.get("reviewer")) and _text(x.get("notes")) for k,x in v.items())
    if kind=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(kind)

def validate_environment_inputs(payload:Mapping[str,Any]):
    issues=[]
    for n,title,field,kind in CONTRACTS:
        if field not in payload: issues.append(EnvironmentIssue(n,field,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(kind,payload[field]): issues.append(EnvironmentIssue(n,field,"INVALID",f"Invalid input for source item {n}: {title}"))
    locs=payload.get("locations",[])
    ids=[x.get("location_id") for x in locs if isinstance(x,Mapping)]
    if len(ids)!=len(set(ids)): issues.append(EnvironmentIssue(213,"locations","DUPLICATE_LOCATION_ID","Location IDs must be unique"))
    known=set(ids)
    for field in ("architecture","natural_environments","interiors","exteriors","landscapes","vegetation","environment_objects","transport","furniture","household_props","interactive_props","object_scales","materials","color_solutions","object_states","weather_conditions","times_of_day","seasonal_features","atmospheric_conditions","environment_concept_art","location_design_sheets","environment_turnarounds"):
        value=payload.get(field)
        if isinstance(value,Mapping) and any(k not in known for k in value):
            n=next(n for n,_,f,_ in CONTRACTS if f==field)
            issues.append(EnvironmentIssue(n,field,"UNKNOWN_LOCATION_REFERENCE","Keys must reference declared location IDs"))
    for field in ("spatial_continuity_review","staging_suitability_review"):
        value=payload.get(field)
        if isinstance(value,Mapping) and set(value)!=known:
            n=next(n for n,_,f,_ in CONTRACTS if f==field)
            issues.append(EnvironmentIssue(n,field,"REVIEW_COVERAGE_MISMATCH","Every location must have a review result"))
        if isinstance(value,Mapping) and any(x.get("result")!="pass" for x in value.values() if isinstance(x,Mapping)):
            n=next(n for n,_,f,_ in CONTRACTS if f==field)
            issues.append(EnvironmentIssue(n,field,"REVIEW_NOT_PASSED","All location reviews must pass"))
    approval=payload.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        required=("environment_concept_art","location_design_sheets","environment_turnarounds","prop_design_sheets","environment_bible")
        missing=[f for f in required if f not in payload or not _valid("artifact_map" if f!="environment_bible" else "artifact",payload[f])]
        if missing: issues.append(EnvironmentIssue(242,"approval","APPROVAL_WITHOUT_ARTIFACTS",f"Missing required artifacts: {', '.join(missing)}"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_environment_package(payload:Mapping[str,Any],*,character_package_sha256:str):
    issues=validate_environment_inputs(payload)
    if not _text(character_package_sha256) or len(character_package_sha256)!=64 or any(c not in "0123456789abcdef" for c in character_package_sha256.lower()):
        issues.append(EnvironmentIssue(242,"character_package_sha256","INVALID_UPSTREAM_EVIDENCE","Valid Stage 08 Character Package SHA-256 required"))
    approval=payload.get("approval",{})
    approved=isinstance(approval,Mapping) and approval.get("approved") is True
    body={"artifact_type":"GENESIS_ENVIRONMENT_AND_PROPS_PACKAGE","schema_version":"1.0.0","source_items":[n for n,*_ in CONTRACTS],"upstream":{"stage":8,"character_package_sha256":character_package_sha256},"payload":dict(payload),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_STYLE_DEVELOPMENT" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
