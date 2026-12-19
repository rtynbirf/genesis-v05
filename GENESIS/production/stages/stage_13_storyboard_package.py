"""Stage 13 — storyboard package (source items 317–345)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(317,"Перевод сценария в визуальную последовательность.","visual_sequence","shot_map"),
(318,"Разработка панелей раскадровки.","storyboard_panels","panel_map"),
(319,"Определение каждого визуального события.","visual_events","shot_map"),
(320,"Определение действий персонажей.","character_actions","shot_map"),
(321,"Определение реакций персонажей.","character_reactions","shot_map"),
(322,"Определение мизансцен.","staging","shot_map"),
(323,"Определение крупности каждого кадра.","shot_sizes","shot_map"),
(324,"Определение ракурсов.","angles","shot_map"),
(325,"Определение направления движения.","movement_directions","shot_map"),
(326,"Определение положения камеры.","camera_positions","shot_map"),
(327,"Определение переходов между кадрами.","shot_transitions","shot_map"),
(328,"Определение экранных направлений.","screen_directions","shot_map"),
(329,"Разработка выразительных поз.","expressive_poses","shot_map"),
(330,"Разработка ключевых эмоциональных моментов.","emotional_beats","shot_map"),
(331,"Разработка визуальных пауз.","visual_pauses","shot_map"),
(332,"Разработка комедийного тайминга.","comedy_timing","shot_map"),
(333,"Разработка динамики действия.","action_dynamics","shot_map"),
(334,"Определение приблизительной продолжительности кадров.","estimated_durations","duration_map"),
(335,"Добавление диалоговых маркеров.","dialogue_markers","marker_list"),
(336,"Добавление звуковых маркеров.","sound_markers","marker_list"),
(337,"Добавление музыкальных маркеров.","music_markers","marker_list"),
(338,"Проверка непрерывности действия.","action_continuity_review","review"),
(339,"Проверка пространственной логики.","spatial_logic_review","review"),
(340,"Проверка понятности сцены без диалогов.","silent_comprehension_review","review"),
(341,"Проведение режиссёрского просмотра.","director_review","review_record"),
(342,"Получение обратной связи.","feedback","feedback"),
(343,"Переработка раскадровки.","revision_record","revision"),
(344,"Повторная проверка.","recheck","review"),
(345,"Утверждение Storyboard Package.","approval","approval"),
]
@dataclass(frozen=True)
class StoryboardIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _review(v): return isinstance(v,Mapping) and v.get("result") in ("pass","revise","fail") and _text(v.get("reviewer")) and _text(v.get("notes"))
def _valid(kind,v):
    if kind=="shot_map": return isinstance(v,Mapping) and bool(v) and all(_text(k) and (_text(x) or isinstance(x,(Mapping,list))) for k,x in v.items())
    if kind=="panel_map": return isinstance(v,Mapping) and bool(v) and all(_text(k) and _artifact(x) for k,x in v.items())
    if kind=="duration_map": return isinstance(v,Mapping) and bool(v) and all(_text(k) and isinstance(x,(int,float)) and not isinstance(x,bool) and x>0 for k,x in v.items())
    if kind=="marker_list": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("marker_id")) and _text(x.get("shot_id")) and _text(x.get("content")) for x in v)
    if kind=="review": return _review(v)
    if kind=="review_record": return isinstance(v,Mapping) and _text(v.get("reviewer")) and _text(v.get("review_date")) and _text(v.get("decision")) and _text(v.get("notes"))
    if kind=="feedback": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("source")) and _text(x.get("comment")) and _text(x.get("disposition")) for x in v)
    if kind=="revision": return isinstance(v,Mapping) and _text(v.get("revision_id")) and _text(v.get("summary")) and isinstance(v.get("changed_shots"),list)
    if kind=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(kind)

def validate_storyboard_inputs(payload:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in payload: issues.append(StoryboardIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,payload[f]): issues.append(StoryboardIssue(n,f,"INVALID",f"Invalid storyboard input for source item {n}: {title}"))
    seq=payload.get("visual_sequence")
    shot_ids=set(seq) if isinstance(seq,Mapping) else set()
    for n,_,f,k in CONTRACTS:
        v=payload.get(f)
        if k in ("shot_map","duration_map","panel_map") and isinstance(v,Mapping) and set(v)!=shot_ids:
            issues.append(StoryboardIssue(n,f,"SHOT_COVERAGE_MISMATCH","Every storyboard shot must be represented consistently"))
    for f in ("dialogue_markers","sound_markers","music_markers"):
        v=payload.get(f)
        if isinstance(v,list) and any(x.get("shot_id") not in shot_ids for x in v if isinstance(x,Mapping)):
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(StoryboardIssue(n,f,"UNKNOWN_SHOT_REFERENCE","Marker references an unknown shot"))
    for f in ("action_continuity_review","spatial_logic_review","silent_comprehension_review","recheck"):
        v=payload.get(f)
        if isinstance(v,Mapping) and v.get("result")!="pass":
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(StoryboardIssue(n,f,"REVIEW_NOT_PASSED","Storyboard review must pass"))
    approval=payload.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        if not isinstance(payload.get("recheck"),Mapping) or payload["recheck"].get("result")!="pass":
            issues.append(StoryboardIssue(345,"approval","FINAL_RECHECK_REQUIRED","Final recheck must pass before approval"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_storyboard_package(payload:Mapping[str,Any],*,script_package_sha256:str,camera_package_sha256:str,composition_package_sha256:str):
    issues=validate_storyboard_inputs(payload)
    for f,v in (("script_package_sha256",script_package_sha256),("camera_package_sha256",camera_package_sha256),("composition_package_sha256",composition_package_sha256)):
        if not _text(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()):
            issues.append(StoryboardIssue(345,f,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence is required"))
    approved=isinstance(payload.get("approval"),Mapping) and payload["approval"].get("approved") is True
    body={"artifact_type":"GENESIS_STORYBOARD_PACKAGE","schema_version":"1.0.0","source_items":list(range(317,346)),"upstream":{"stage_05_script_package_sha256":script_package_sha256,"stage_11_composition_package_sha256":composition_package_sha256,"stage_12_camera_package_sha256":camera_package_sha256},"payload":dict(payload),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_ANIMATIC" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
