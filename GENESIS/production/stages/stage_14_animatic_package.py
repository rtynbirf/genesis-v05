"""Stage 14 — animatic and editorial timing package (346–366)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(346,"Сборка раскадровки в виде последовательности.","sequence_assembly","artifact"),
(347,"Назначение продолжительности каждому кадру.","shot_durations","duration_map"),
(348,"Определение общей продолжительности сцен.","scene_durations","duration_map"),
(349,"Добавление временных диалогов.","temp_dialogue","track"),
(350,"Добавление временного музыкального сопровождения.","temp_music","track"),
(351,"Добавление временных звуковых эффектов.","temp_sfx","track"),
(352,"Синхронизация звука и изображения.","av_sync","sync"),
(353,"Настройка переходов.","transitions","mapping"),
(354,"Настройка ритма.","rhythm","mapping"),
(355,"Настройка пауз.","pauses","mapping"),
(356,"Настройка темпа комедийных моментов.","comedy_pacing","mapping"),
(357,"Проверка эмоционального ритма.","emotional_rhythm_review","review"),
(358,"Проверка драматургического напряжения.","dramatic_tension_review","review"),
(359,"Проверка непрерывности повествования.","narrative_continuity_review","review"),
(360,"Проверка общей продолжительности.","runtime_review","runtime_review"),
(361,"Проведение режиссёрского просмотра.","director_review","review_record"),
(362,"Проведение редакторского просмотра.","editor_review","review_record"),
(363,"Сбор замечаний.","notes","notes"),
(364,"Корректировка монтажа.","edit_revision","revision"),
(365,"Повторная сборка.","rebuild","artifact"),
(366,"Утверждение Animatic Package.","approval","approval"),
]
@dataclass(frozen=True)
class AnimaticIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _review(v): return isinstance(v,Mapping) and v.get("result") in ("pass","revise","fail") and _text(v.get("reviewer")) and _text(v.get("notes"))
def _valid(k,v):
    if k=="artifact": return _artifact(v)
    if k=="duration_map": return isinstance(v,Mapping) and bool(v) and all(_text(x) and isinstance(y,(int,float)) and not isinstance(y,bool) and y>0 for x,y in v.items())
    if k=="track": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("clip_id")) and _text(x.get("uri")) and _text(x.get("start_shot_id")) and isinstance(x.get("start_seconds"),(int,float)) and x.get("start_seconds")>=0 and isinstance(x.get("duration_seconds"),(int,float)) and x.get("duration_seconds")>0 for x in v)
    if k=="sync": return isinstance(v,Mapping) and v.get("result") in ("pass","fail") and _text(v.get("method")) and _text(v.get("notes"))
    if k=="mapping": return isinstance(v,Mapping) and bool(v) and all(_text(x) and (_text(y) or isinstance(y,(Mapping,list,int,float))) for x,y in v.items())
    if k=="review": return _review(v)
    if k=="runtime_review": return isinstance(v,Mapping) and v.get("result") in ("pass","fail") and isinstance(v.get("actual_seconds"),(int,float)) and v["actual_seconds"]>0 and isinstance(v.get("target_seconds"),(int,float)) and v["target_seconds"]>0 and isinstance(v.get("tolerance_seconds"),(int,float)) and v["tolerance_seconds"]>=0 and _text(v.get("reviewer"))
    if k=="review_record": return isinstance(v,Mapping) and _text(v.get("reviewer")) and _text(v.get("review_date")) and _text(v.get("decision")) and _text(v.get("notes"))
    if k=="notes": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("note_id")) and _text(x.get("source")) and _text(x.get("comment")) and _text(x.get("disposition")) for x in v)
    if k=="revision": return isinstance(v,Mapping) and _text(v.get("revision_id")) and _text(v.get("summary")) and isinstance(v.get("changed_shots"),list)
    if k=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(k)

def validate_animatic_inputs(p:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in p: issues.append(AnimaticIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,p[f]): issues.append(AnimaticIssue(n,f,"INVALID",f"Invalid animatic input for source item {n}: {title}"))
    shot_d=p.get("shot_durations")
    if isinstance(shot_d,Mapping):
        scene_d=p.get("scene_durations")
        if isinstance(scene_d,Mapping):
            # Scene durations are expected to equal the sum of their constituent shots.
            membership=p.get("shot_to_scene")
            if isinstance(membership,Mapping):
                totals={}
                for shot,dur in shot_d.items():
                    scene=membership.get(shot)
                    if scene: totals[scene]=totals.get(scene,0)+dur
                for scene,dur in scene_d.items():
                    if scene not in totals or abs(totals[scene]-dur)>0.05:
                        issues.append(AnimaticIssue(348,"scene_durations","SCENE_DURATION_MISMATCH",f"Scene {scene} duration must equal its shot durations"))
        for f in ("temp_dialogue","temp_music","temp_sfx"):
            clips=p.get(f)
            if isinstance(clips,list) and any(x.get("start_shot_id") not in shot_d for x in clips if isinstance(x,Mapping)):
                n=next(n for n,_,field,_ in CONTRACTS if field==f)
                issues.append(AnimaticIssue(n,f,"UNKNOWN_SHOT_REFERENCE","Audio clip references unknown storyboard shot"))
    sync=p.get("av_sync")
    if isinstance(sync,Mapping) and sync.get("result")!="pass":
        issues.append(AnimaticIssue(352,"av_sync","AV_SYNC_FAILED","Audio and picture synchronization must pass"))
    runtime=p.get("runtime_review")
    if isinstance(runtime,Mapping) and runtime.get("result")=="pass" and abs(runtime["actual_seconds"]-runtime["target_seconds"])>runtime["tolerance_seconds"]:
        issues.append(AnimaticIssue(360,"runtime_review","RUNTIME_OUT_OF_TOLERANCE","Runtime result cannot pass outside declared tolerance"))
    for f in ("emotional_rhythm_review","dramatic_tension_review","narrative_continuity_review","runtime_review"):
        v=p.get(f)
        if isinstance(v,Mapping) and v.get("result")!="pass":
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(AnimaticIssue(n,f,"REVIEW_NOT_PASSED","Animatic review must pass"))
    approval=p.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        for f in ("rebuild","av_sync","runtime_review"):
            v=p.get(f)
            ok=_artifact(v) if f=="rebuild" else isinstance(v,Mapping) and v.get("result")=="pass"
            if not ok: issues.append(AnimaticIssue(366,"approval","FINAL_DELIVERY_GATE_FAILED",f"{f} must be complete and pass"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_animatic_package(p:Mapping[str,Any],*,storyboard_package_sha256:str,script_package_sha256:str):
    issues=validate_animatic_inputs(p)
    for f,v in (("storyboard_package_sha256",storyboard_package_sha256),("script_package_sha256",script_package_sha256)):
        if not _text(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()):
            issues.append(AnimaticIssue(366,f,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence required"))
    approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
    body={"artifact_type":"GENESIS_ANIMATIC_PACKAGE","schema_version":"1.0.0","source_items":list(range(346,367)),"upstream":{"stage_05_script_package_sha256":script_package_sha256,"stage_13_storyboard_package_sha256":storyboard_package_sha256},"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_PREVIS" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
