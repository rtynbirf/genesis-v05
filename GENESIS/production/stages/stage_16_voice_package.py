"""Stage 16 — dialogue, voice casting and recording package (383–411)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

CONTRACTS=[
(383,"Составление списка голосовых ролей.","voice_roles","role_map"),
(384,"Определение требований к каждому голосу.","voice_requirements","role_map"),
(385,"Кастинг исполнителей.","casting","role_map"),
(386,"Прослушивание голосовых проб.","auditions","role_map"),
(387,"Выбор исполнителей.","cast_selection","selection"),
(388,"Разработка произношения имён и терминов.","pronunciation_guide","artifact"),
(389,"Подготовка окончательных реплик.","final_lines","artifact"),
(390,"Подготовка дикторского текста.","narration_text","artifact"),
(391,"Подготовка режиссёрских инструкций.","performance_direction","artifact"),
(392,"Подготовка Recording Script.","recording_script","artifact"),
(393,"Подготовка студии или системы записи.","recording_setup","setup"),
(394,"Настройка микрофонов.","microphone_setup","setup"),
(395,"Проверка уровня сигнала.","signal_check","technical_check"),
(396,"Проверка акустики помещения.","room_acoustics_check","technical_check"),
(397,"Проверка фонового шума.","noise_floor_check","technical_check"),
(398,"Запись диалогов.","dialogue_recordings","recordings"),
(399,"Запись альтернативных вариантов реплик.","alternate_line_recordings","recordings"),
(400,"Запись дополнительных эмоциональных исполнений.","emotional_performance_recordings","recordings"),
(401,"Запись реакций, вздохов, смеха и вокализаций.","vocalizations","recordings"),
(402,"Запись групповых реплик, если необходима.","group_recordings","recordings"),
(403,"Запись дополнительных голосовых материалов.","additional_voice_materials","recordings"),
(404,"Режиссура исполнения.","performance_direction_log","log"),
(405,"Отбор лучших дублей.","take_selection","selection_log"),
(406,"Удаление технически непригодных записей.","technical_rejections","rejection_log"),
(407,"Очистка и редактирование диалогов.","dialogue_edits","edit_log"),
(408,"Синхронизация реплик.","line_sync","sync"),
(409,"Создание Dialogue Edit.","dialogue_edit","artifact"),
(410,"Создание Voice Library.","voice_library","artifact"),
(411,"Утверждение голосовых материалов.","approval","approval"),
]
@dataclass(frozen=True)
class VoiceIssue:
    source_number:int
    field:str
    code:str
    message:str

def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def _valid(k,v):
    if k=="artifact": return _artifact(v)
    if k in ("role_map",): return isinstance(v,Mapping) and bool(v) and all(_text(x) and isinstance(y,(Mapping,str)) for x,y in v.items())
    if k=="selection": return isinstance(v,Mapping) and bool(v) and all(_text(x) and _text(y) for x,y in v.items())
    if k=="setup": return isinstance(v,Mapping) and bool(v) and all(_text(x) and (_text(y) or isinstance(y,(int,float,bool,Mapping,list))) for x,y in v.items())
    if k=="technical_check": return isinstance(v,Mapping) and v.get("result") in ("pass","fail") and _text(v.get("operator")) and _text(v.get("notes"))
    if k=="recordings": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("recording_id")) and _text(x.get("role_id")) and _text(x.get("uri")) and _text(x.get("take_id")) for x in v)
    if k=="log": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("entry_id")) and _text(x.get("director")) and _text(x.get("notes")) for x in v)
    if k=="selection_log": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("recording_id")) and _text(x.get("decision")) and _text(x.get("reason")) for x in v)
    if k=="rejection_log": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("recording_id")) and _text(x.get("reason")) for x in v)
    if k=="edit_log": return isinstance(v,list) and all(isinstance(x,Mapping) and _text(x.get("edit_id")) and _text(x.get("recording_id")) and _text(x.get("operation")) for x in v)
    if k=="sync": return isinstance(v,Mapping) and v.get("result") in ("pass","fail") and _text(v.get("method")) and _text(v.get("notes"))
    if k=="approval": return isinstance(v,Mapping) and v.get("approved") in (True,False) and _text(v.get("approver")) and _text(v.get("decision_id"))
    raise ValueError(k)

def validate_voice_inputs(p:Mapping[str,Any]):
    issues=[]
    for n,title,f,k in CONTRACTS:
        if f not in p: issues.append(VoiceIssue(n,f,"MISSING",f"Missing source item {n}: {title}"))
        elif not _valid(k,p[f]): issues.append(VoiceIssue(n,f,"INVALID",f"Invalid voice input for source item {n}: {title}"))
    roles=p.get("voice_roles")
    role_ids=set(roles) if isinstance(roles,Mapping) else set()
    for f in ("voice_requirements","casting","auditions"):
        v=p.get(f)
        if isinstance(v,Mapping) and set(v)!=role_ids:
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(VoiceIssue(n,f,"ROLE_COVERAGE_MISMATCH","Every voice role must have matching requirements, casting and audition records"))
    selection=p.get("cast_selection")
    if isinstance(selection,Mapping) and role_ids and set(selection)!=role_ids:
        issues.append(VoiceIssue(387,"cast_selection","ROLE_COVERAGE_MISMATCH","Every defined voice role requires an explicit casting decision"))
    for f in ("dialogue_recordings","alternate_line_recordings","emotional_performance_recordings","vocalizations","group_recordings","additional_voice_materials"):
        v=p.get(f)
        if isinstance(v,list) and any(x.get("role_id") not in role_ids for x in v if isinstance(x,Mapping)):
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(VoiceIssue(n,f,"UNKNOWN_ROLE_REFERENCE","Recording references an undefined voice role"))
    for f in ("signal_check","room_acoustics_check","noise_floor_check"):
        v=p.get(f)
        if isinstance(v,Mapping) and v.get("result")!="pass":
            n=next(n for n,_,field,_ in CONTRACTS if field==f)
            issues.append(VoiceIssue(n,f,"RECORDING_ENVIRONMENT_FAILED","Recording environment must pass technical checks"))
    sync=p.get("line_sync")
    if isinstance(sync,Mapping) and sync.get("result")!="pass":
        issues.append(VoiceIssue(408,"line_sync","SYNC_FAILED","Dialogue line synchronization must pass"))
    approval=p.get("approval")
    if isinstance(approval,Mapping) and approval.get("approved") is True:
        for f in ("signal_check","room_acoustics_check","noise_floor_check","line_sync"):
            if not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass":
                issues.append(VoiceIssue(411,"approval","APPROVAL_GATE_FAILED",f"{f} must pass"))
        for f in ("dialogue_edit","voice_library"):
            if not _artifact(p.get(f)):
                issues.append(VoiceIssue(411,"approval","DELIVERABLE_REQUIRED",f"{f} must be delivered"))
    return issues

def _canonical(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_voice_package(p:Mapping[str,Any],*,script_package_sha256:str,animatic_package_sha256:str):
    issues=validate_voice_inputs(p)
    for f,v in (("script_package_sha256",script_package_sha256),("animatic_package_sha256",animatic_package_sha256)):
        if not _text(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()):
            issues.append(VoiceIssue(411,f,"INVALID_UPSTREAM_EVIDENCE","Valid upstream SHA-256 evidence required"))
    approved=isinstance(p.get("approval"),Mapping) and p["approval"]["approved"] is True
    body={"artifact_type":"GENESIS_VOICE_PACKAGE","schema_version":"1.0.0","source_items":list(range(383,412)),"upstream":{"stage_05_script_package_sha256":script_package_sha256,"stage_14_animatic_package_sha256":animatic_package_sha256},"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_DIALOGUE_INTEGRATION" if approved else "HUMAN_APPROVAL_REQUIRED")}
    body["sha256"]=hashlib.sha256(_canonical(body).encode()).hexdigest()
    return body
