"""Stage 17 — temporary sound foundation and sound-design package (412–424)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(412,"Создание временного звукового монтажа.","temp_sound_edit","artifact"),
(413,"Определение звуковой атмосферы каждой сцены.","scene_atmospheres","scene_map"),
(414,"Определение звуковых акцентов.","sound_accents","cue_map"),
(415,"Разработка предварительной музыкальной концепции.","temp_music_concept","artifact"),
(416,"Определение мест музыкальных вступлений.","music_entries","cue_map"),
(417,"Определение мест музыкальных завершений.","music_exits","cue_map"),
(418,"Разработка звуковых переходов.","sound_transitions","cue_map"),
(419,"Определение акустических характеристик локаций.","location_acoustics","scene_map"),
(420,"Создание предварительного Sound Design.","sound_design","artifact"),
(421,"Создание Sound Cue Sheet.","sound_cue_sheet","artifact"),
(422,"Синхронизация звука с аниматиком.","animatic_sync","sync"),
(423,"Проверка звуковой драматургии.","sound_story_review","review"),
(424,"Утверждение временной звуковой основы.","approval","approval"),
]
@dataclass(frozen=True)
class SoundIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _valid(k,v):
    if k=="artifact": return _artifact(v)
    if k=="scene_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and isinstance(y,(str,Mapping,list)) for x,y in v.items())
    if k=="cue_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and isinstance(y,(str,Mapping,list)) for x,y in v.items())
    if k=="sync": return isinstance(v,Mapping) and v.get("result") in ("pass","fail") and _text(v.get("method")) and _text(v.get("notes"))
    if k=="review": return isinstance(v,Mapping) and v.get("result") in ("pass","revise","fail") and _text(v.get("reviewer")) and _text(v.get("notes"))
    if k=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(k)

def validate_sound_inputs(p:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in p: issues.append(SoundIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,p[f]): issues.append(SoundIssue(n,f,"INVALID",f"Invalid sound input for source item {n}: {title}"))
    scenes=p.get("scene_atmospheres")
    scene_ids=set(scenes) if isinstance(scenes,Mapping) else set()
    for f in ("location_acoustics",):
        v=p.get(f)
        if isinstance(v,Mapping) and set(v)!=scene_ids:
            issues.append(SoundIssue(419,f,"SCENE_COVERAGE_MISMATCH","Acoustic profile must cover each scene represented in the sound plan"))
    known=set()
    for f in ("sound_accents","music_entries","music_exits","sound_transitions"):
        v=p.get(f)
        if isinstance(v,Mapping):
            for key,value in v.items():
                if isinstance(value,Mapping):
                    cue_id=value.get("cue_id")
                    if cue_id: known.add(cue_id)
                    scene_id=value.get("scene_id")
                    if scene_id and scene_ids and scene_id not in scene_ids:
                        n=next(n for n,_,field,_ in CONTRACTS if field==f)
                        issues.append(SoundIssue(n,f,"UNKNOWN_SCENE_REFERENCE",f"Cue {key} references unknown scene {scene_id}"))
    sync=p.get("animatic_sync")
    if isinstance(sync,Mapping) and sync.get("result")!="pass":
        issues.append(SoundIssue(422,"animatic_sync","SYNC_FAILED","Sound must synchronize with the approved animatic"))
    review=p.get("sound_story_review")
    if isinstance(review,Mapping) and review.get("result")!="pass":
        issues.append(SoundIssue(423,"sound_story_review","REVIEW_NOT_PASSED","Sound dramaturgy review must pass"))
    approval=p.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        for f in ("temp_sound_edit","temp_music_concept","sound_design","sound_cue_sheet"):
            if not _artifact(p.get(f)):
                issues.append(SoundIssue(424,"approval","DELIVERABLE_REQUIRED",f"{f} must be delivered"))
        for f in ("animatic_sync","sound_story_review"):
            if not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass":
                issues.append(SoundIssue(424,"approval","APPROVAL_GATE_FAILED",f"{f} must pass"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_sound_foundation_package(p:Mapping[str,Any],*,voice_package_sha256:str,animatic_package_sha256:str,environment_package_sha256:str):
    issues=validate_sound_inputs(p)
    for f,v in (("voice_package_sha256",voice_package_sha256),("animatic_package_sha256",animatic_package_sha256),("environment_package_sha256",environment_package_sha256)):
        if not _text(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()):
            issues.append(SoundIssue(424,f,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence required"))
    approved=isinstance(p.get("approval"),Mapping) and p["approval"]["approved"] is True
    body={"artifact_type":"GENESIS_TEMP_SOUND_FOUNDATION_PACKAGE","schema_version":"1.0.0","source_items":list(range(412,425)),"upstream":{"stage_09_environment_package_sha256":environment_package_sha256,"stage_14_animatic_package_sha256":animatic_package_sha256,"stage_16_voice_package_sha256":voice_package_sha256},"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_FINAL_SOUND_DESIGN" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
