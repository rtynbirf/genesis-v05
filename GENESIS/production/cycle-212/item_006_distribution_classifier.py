#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-006: define distribution and release channels separately from playback platforms."""
from __future__ import annotations
import argparse, json, sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-006"
VERSION="1.1.0"
CHANNELS={"cinema","television","youtube","streaming_service","social_network","educational_portal","owned_website","festival","physical_media","other"}
MODELS={"exclusive","simultaneous","windowed","on_demand","broadcast_schedule","campaign","undecided"}
@dataclass
class DistributionDecision:
    item_id:str
    algorithm_version:str
    status:str
    primary_channel:dict[str,Any]|None
    secondary_channels:list[dict[str,Any]]
    release_model:str|None
    release_territories:list[str]
    localization_languages:list[str]
    rights_status:str
    rationale:str|None
    distinction_from_viewing_platform:str
    platform_alignment:dict[str,Any]
    confidence:float
    reasons:list[str]
    warnings:list[str]
    required_followups:list[str]
    requires_human_approval:bool=True
    decision:dict[str,Any]|None=None

def _channel(value:Any,field:str)->dict[str,Any]:
    if not isinstance(value,dict): raise ValueError(f"{field} должен быть объектом")
    name,kind=value.get("name"),value.get("category")
    if not isinstance(name,str) or not name.strip(): raise ValueError(f"{field}.name обязателен")
    if kind not in CHANNELS: raise ValueError(f"{field}.category должен быть одним из: {', '.join(sorted(CHANNELS))}")
    result={"name":name.strip(),"category":kind}
    for key in ("notes","expected_date"):
        v=value.get(key)
        if v is not None and (not isinstance(v,str) or not v.strip()): raise ValueError(f"{field}.{key} должен быть непустой строкой")
        if v: result[key]=v.strip()
    return result

def _string_list(value:Any,field:str)->list[str]:
    if not isinstance(value,list) or any(not isinstance(x,str) or not x.strip() for x in value):
        raise ValueError(f"{field} должен быть массивом непустых строк")
    cleaned=[x.strip() for x in value]
    if len({x.casefold() for x in cleaned})!=len(cleaned): raise ValueError(f"{field} содержит дубликаты")
    return cleaned

def _valid_aware_timestamp(value:Any)->bool:
    if not isinstance(value,str) or not value.strip(): return False
    try: parsed=datetime.fromisoformat(value.strip().replace("Z","+00:00"))
    except ValueError: return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None

def classify(brief:dict[str,Any])->DistributionDecision:
    if not isinstance(brief,dict): raise ValueError("brief должен быть JSON-объектом")
    raw=brief.get("distribution")
    if raw is not None and not isinstance(raw,dict): raise ValueError("distribution должен быть объектом")
    raw=raw or {}
    primary_raw=raw.get("primary_channel")
    primary=_channel(primary_raw,"distribution.primary_channel") if primary_raw is not None else None
    secondary_raw=raw.get("secondary_channels",[])
    if not isinstance(secondary_raw,list): raise ValueError("secondary_channels должен быть массивом")
    secondary=[_channel(x,f"secondary_channels[{i}]") for i,x in enumerate(secondary_raw)]
    names=[x["name"].casefold() for x in ([primary] if primary else [])+secondary]
    if len(names)!=len(set(names)): raise ValueError("Каналы распространения должны иметь уникальные названия")
    model=raw.get("release_model")
    if model is not None and model not in MODELS: raise ValueError(f"Недопустимая release_model: {model}")
    territories=_string_list(raw.get("release_territories",[]),"release_territories")
    languages=_string_list(raw.get("localization_languages",[]),"localization_languages")
    rights=raw.get("rights_status","UNKNOWN")
    if rights not in {"UNKNOWN","OWNED_OR_CLEARED","LICENSE_REQUIRED","RESTRICTED","PUBLIC_DOMAIN"}:
        raise ValueError("Недопустимый rights_status")
    rationale=raw.get("rationale")
    if rationale is not None and (not isinstance(rationale,str) or not rationale.strip()): raise ValueError("rationale должен быть непустой строкой")
    alignment=raw.get("platform_alignment",{})
    if not isinstance(alignment,dict): raise ValueError("platform_alignment должен быть объектом")
    alignment_clean={}
    for key in ("viewing_platforms_reviewed","technical_delivery_reviewed","rights_reviewed","accessibility_reviewed"):
        val=alignment.get(key,False)
        if not isinstance(val,bool): raise ValueError(f"platform_alignment.{key} должен быть boolean")
        alignment_clean[key]=val
    follow=[];warnings=[];reasons=[]
    if not primary: follow.append("Указать основной канал распространения.")
    if not rationale: follow.append("Обосновать выбор канала с учётом цели, аудитории и предполагаемой платформы просмотра.")
    if model is None: follow.append("Определить модель релиза: эксклюзивная, одновременная, оконная, по расписанию, кампания или пока не определена.")
    if not territories: follow.append("Указать территории распространения либо явно зафиксировать, что география ещё не определена.")
    if not languages: follow.append("Указать языки оригинала/локализации либо явно зафиксировать отсутствие локализации.")
    if rights=="UNKNOWN": follow.append("Проверить права на сценарий, музыку, изображения, голоса, бренды и сторонние материалы.")
    if primary: reasons.append("Канал распространения задан явно и отделён от среды воспроизведения зрителя.")
    if rights in {"LICENSE_REQUIRED","RESTRICTED"}: warnings.append("Права могут ограничивать каналы, территории, сроки или способы распространения; требуется юридическая проверка.")
    if not all(alignment_clean.values()): warnings.append("Не все проверки согласования с платформой просмотра, техдоставки, прав и доступности подтверждены.")
    status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    approval=raw.get("decision")
    approved=(isinstance(approval,dict) and approval.get("status")=="APPROVED"
              and isinstance(approval.get("approved_by"),str) and bool(approval["approved_by"].strip())
              and _valid_aware_timestamp(approval.get("approved_at")))
    if isinstance(approval,dict) and approval.get("status")=="APPROVED" and not approved:
        warnings.append("Аттестация APPROVED неполная или некорректная: нужны непустой approved_by и ISO-8601 approved_at с часовым поясом.")
        status="NEEDS_REVIEW"
    if approved and status=="READY_FOR_APPROVAL": status="LOCKED"
    elif approved: warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
    return DistributionDecision(
        item_id=ITEM_ID, algorithm_version=VERSION, status=status,
        primary_channel=primary, secondary_channels=secondary, release_model=model,
        release_territories=territories, localization_languages=languages,
        rights_status=rights, rationale=rationale.strip() if rationale else None,
        distinction_from_viewing_platform="GEN-PROD-005 фиксирует среду просмотра зрителя; GEN-PROD-006 фиксирует канал, модель и географию распространения.",
        platform_alignment=alignment_clean, confidence=1.0 if primary and rationale else 0.0,
        reasons=reasons, warnings=warnings, required_followups=follow,
        requires_human_approval=True, decision=approval if status=="LOCKED" else None)

def main()->int:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    try:
        result=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
        if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(result,encoding="utf-8")
        else:print(result,end="")
        return 0 if json.loads(result)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr);return 1
if __name__=="__main__": raise SystemExit(main())
