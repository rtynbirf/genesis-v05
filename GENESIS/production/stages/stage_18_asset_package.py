"""Stage 18 — production asset registry and package (425–440)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(425,"Создание полного перечня персонажей и объектов.","asset_inventory","asset_map"),
(426,"Назначение уникальных Asset ID.","asset_ids","id_map"),
(427,"Определение типа каждого ассета.","asset_types","asset_map"),
(428,"Определение приоритета производства.","priorities","asset_map"),
(429,"Определение зависимостей.","dependencies","dependency_map"),
(430,"Назначение ответственных.","owners","asset_map"),
(431,"Создание Asset Tracking.","asset_tracking","artifact"),
(432,"Разработка технических спецификаций ассетов.","technical_specs","asset_map"),
(433,"Создание шаблонов файлов.","file_templates","artifact_map"),
(434,"Создание базовых сцен и структур коллекций.","scene_templates","artifact_map"),
(435,"Создание библиотек повторно используемых элементов.","reusable_libraries","artifact_map"),
(436,"Подготовка исходных референсов.","source_references","reference_map"),
(437,"Подготовка производственных инструкций.","production_instructions","artifact"),
(438,"Проверка соответствия визуальной библии.","visual_bible_review","review"),
(439,"Создание Asset Package.","asset_package","artifact"),
(440,"Регистрация ассетов в общей базе.","database_registration","registration"),
]
@dataclass(frozen=True)
class AssetIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _valid(k,v):
    if k=="artifact": return _artifact(v)
    if k=="asset_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and isinstance(y,(str,Mapping,list)) for x,y in v.items())
    if k=="id_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and _text(y) for x,y in v.items()) and len(set(v.values()))==len(v)
    if k=="dependency_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and isinstance(y,list) and all(_text(z) for z in y) for x,y in v.items())
    if k=="artifact_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and _artifact(y) for x,y in v.items())
    if k=="reference_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and isinstance(y,list) and all(_text(z) for z in y) for x,y in v.items())
    if k=="review": return isinstance(v,Mapping) and v.get("result") in ("pass","revise","fail") and _text(v.get("reviewer")) and _text(v.get("notes"))
    if k=="registration": return isinstance(v,Mapping) and v.get("registered") in (True,False) and _text(v.get("database")) and _text(v.get("record_id"))
    raise ValueError(k)

def validate_asset_inputs(p:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in p: issues.append(AssetIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,p[f]): issues.append(AssetIssue(n,f,"INVALID",f"Invalid asset input for source item {n}: {title}"))
    inventory=p.get("asset_inventory")
    ids=p.get("asset_ids")
    if isinstance(inventory,Mapping) and isinstance(ids,Mapping) and set(inventory)!=set(ids):
        issues.append(AssetIssue(426,"asset_ids","ASSET_COVERAGE_MISMATCH","Every inventoried asset must have exactly one Asset ID"))
    for f in ("asset_types","priorities","dependencies","owners","technical_specs","source_references"):
        v=p.get(f)
        if isinstance(v,Mapping) and isinstance(inventory,Mapping) and set(v)!=set(inventory):
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(AssetIssue(n,f,"ASSET_COVERAGE_MISMATCH","Asset metadata must cover the complete inventory"))
    if isinstance(ids,Mapping):
        values=set(ids.values())
        for asset,deps in (p.get("dependencies",{}) if isinstance(p.get("dependencies"),Mapping) else {}).items():
            unknown=set(deps)-set(ids)
            if unknown:
                issues.append(AssetIssue(429,"dependencies","UNKNOWN_DEPENDENCY",f"{asset} depends on unknown assets: {sorted(unknown)}"))
    review=p.get("visual_bible_review")
    if isinstance(review,Mapping) and review.get("result")!="pass":
        issues.append(AssetIssue(438,"visual_bible_review","VISUAL_BIBLE_MISMATCH","Assets must pass Visual Bible compliance review"))
    registration=p.get("database_registration")
    if isinstance(registration,Mapping) and registration.get("registered") is True and not _text(registration.get("record_id")):
        issues.append(AssetIssue(440,"database_registration","REGISTRATION_ID_REQUIRED","Registered assets require database record ID"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_asset_package(p:Mapping[str,Any],*,visual_bible_sha256:str,character_package_sha256:str,environment_package_sha256:str,previs_package_sha256:str):
    issues=validate_asset_inputs(p)
    for f,v in (("visual_bible_sha256",visual_bible_sha256),("character_package_sha256",character_package_sha256),("environment_package_sha256",environment_package_sha256),("previs_package_sha256",previs_package_sha256)):
        if not _text(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()):
            issues.append(AssetIssue(439,f,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence required"))
    registered=isinstance(p.get("database_registration"),Mapping) and p["database_registration"].get("registered") is True
    approved=isinstance(p.get("visual_bible_review"),Mapping) and p["visual_bible_review"].get("result")=="pass"
    body={"artifact_type":"GENESIS_PRODUCTION_ASSET_PACKAGE","schema_version":"1.0.0","source_items":list(range(425,441)),"upstream":{"visual_bible_sha256":visual_bible_sha256,"character_package_sha256":character_package_sha256,"environment_package_sha256":environment_package_sha256,"previs_package_sha256":previs_package_sha256},"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("REGISTERED_AND_READY_FOR_ASSET_BUILD" if registered and approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
