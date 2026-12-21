#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-001: deterministic, explainable work-type classification."""
from __future__ import annotations
import argparse, json, math, sys
from datetime import datetime
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-001"; VERSION="1.0.0"
TYPES={
 "FEATURE_ANIMATION":("Полнометражный мультфильм",False),
 "SHORT_ANIMATION":("Короткометражный мультфильм",False),
 "ANIMATED_SERIES":("Мультсериал",True),
 "SERIES_EPISODE":("Эпизод сериала",True),
 "EDUCATIONAL_VIDEO":("Образовательное видео",False),
 "COMMERCIAL":("Рекламный ролик",False),
 "MUSIC_VIDEO":("Музыкальный клип",False),
 "EXPLAINER":("Объясняющее видео",False),
 "SOCIAL_VIDEO":("Видео для социальных сетей",False),
 "OTHER":("Иной формат",None)}
MEDIUMS={"ANIMATION_2D","ANIMATION_3D","STOP_MOTION","LIVE_ACTION","MOTION_GRAPHICS","HYBRID","MIXED_MEDIA","UNDECIDED"}
DISTRIBUTIONS={"CINEMA","TV","YOUTUBE","STREAMING","SOCIAL","INTERNAL","FESTIVAL","MULTI_PLATFORM","UNDECIDED"}

@dataclass
class Result:
 item_id:str; algorithm_version:str; status:str; work_type:str|None; work_type_label:str|None
 production_medium:str; distribution:list[str]; episodic:bool|None; duration_minutes:float|None
 episode_count:int|None; season_count:int|None; hybrid:bool; confidence:float
 reasons:list[str]; warnings:list[str]; required_followups:list[str]
 requires_human_approval:bool=True; decision:dict[str,Any]|None=None

def number(v,name,integer=False):
 if v is None:return None
 if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 or (integer and int(v)!=v):raise ValueError(f"{name}: недопустимое число")
 return int(v) if integer else float(v)

def valid_approval_timestamp(value):
 if not isinstance(value,str) or not value.strip(): return False
 try:
  parsed=datetime.fromisoformat(value.strip().replace("Z","+00:00"))
  return parsed.tzinfo is not None and parsed.utcoffset() is not None
 except ValueError:
  return False

def classify(b:dict[str,Any])->Result:
 if not isinstance(b,dict):raise ValueError("brief должен быть JSON-объектом")
 raw_type=b.get("work_type")
 if raw_type is not None and not isinstance(raw_type,str):raise ValueError("work_type должен быть строкой")
 t=raw_type.strip().upper() if isinstance(raw_type,str) and raw_type.strip() else None
 if t is not None and t not in TYPES:raise ValueError(f"Неизвестный work_type: {t}")
 m=str(b.get("production_medium","UNDECIDED")).upper()
 if m not in MEDIUMS:raise ValueError(f"Неизвестный production_medium: {m}")
 d=b.get("distribution",["UNDECIDED"]); d=[d] if isinstance(d,str) else d
 if not isinstance(d,list) or not d or any(not isinstance(x,str) for x in d):raise ValueError("distribution должен быть непустым массивом строк")
 d=sorted(set(x.upper() for x in d))
 if set(d)-DISTRIBUTIONS:raise ValueError(f"Неизвестные distribution: {sorted(set(d)-DISTRIBUTIONS)}")
 duration=number(b.get("duration_minutes"),"duration_minutes")
 feature_min=number(b.get("feature_animation_min_minutes",40),"feature_animation_min_minutes")
 if feature_min is None or feature_min<=0:raise ValueError("feature_animation_min_minutes должен быть больше нуля")
 episodes=number(b.get("episode_count"),"episode_count",True); seasons=number(b.get("season_count"),"season_count",True)
 if duration==0 or episodes==0 or seasons==0:raise ValueError("длительность/количество должны быть больше нуля")
 reasons=[]; warnings=[]; follow=[]
 confidence=1.0 if t else 0.0
 if t: reasons.append("Тип явно задан в брифе; алгоритм проверяет согласованность и не переопределяет решение автора.")
 else:
  purpose=str(b.get("primary_purpose","")).upper()
  if b.get("is_episode") is True:t,confidence="SERIES_EPISODE",.96; reasons.append("В брифе явно указан отдельный эпизод.")
  elif episodes is not None or seasons is not None or b.get("episodic") is True:t,confidence="ANIMATED_SERIES",.88; reasons.append("Указана эпизодическая структура.")
  else:
   mapping={"EDUCATION":"EDUCATIONAL_VIDEO","ADVERTISING":"COMMERCIAL","MUSIC":"MUSIC_VIDEO","EXPLANATION":"EXPLAINER","SOCIAL":"SOCIAL_VIDEO"}
   if purpose in mapping:t,confidence=mapping[purpose],.88; reasons.append(f"Тип выведен из основной цели {purpose}.")
   elif duration is not None and duration>=feature_min and m in {"ANIMATION_2D","ANIMATION_3D","STOP_MOTION","HYBRID"}:t,confidence="FEATURE_ANIMATION",.78; reasons.append("Длительность и метод указывают на полнометражную анимацию.")
   elif duration is not None and duration<feature_min and m in {"ANIMATION_2D","ANIMATION_3D","STOP_MOTION","HYBRID"}:t,confidence="SHORT_ANIMATION",.72; reasons.append("Длительность и метод указывают на короткометражную анимацию.")
   else:t,confidence="OTHER",.25; reasons.append("Явных признаков для точной классификации недостаточно.")
 label,episodic=TYPES[t]
 if t=="FEATURE_ANIMATION" and duration is not None and duration<feature_min:warnings.append(f"Длительность ниже настроенного проектного ориентира полнометражного формата ({feature_min:g} мин.).")
 if t=="SHORT_ANIMATION" and duration is not None and duration>=feature_min:warnings.append(f"Длительность достигает настроенного проектного ориентира полнометражного формата ({feature_min:g} мин.).")
 if t not in {"ANIMATED_SERIES","SERIES_EPISODE"} and (b.get("is_episode") is True or b.get("episodic") is True or episodes is not None or seasons is not None):
  warnings.append("Явный тип произведения противоречит признакам эпизодической структуры; требуется сверка Project Brief.")
 if t=="ANIMATED_SERIES" and episodes is None:follow.append("Указать число эпизодов или зафиксировать TBD.")
 if t=="SERIES_EPISODE" and not b.get("series_id"):follow.append("Указать series_id родительского сериала.")
 if t=="OTHER" and not b.get("work_type_description"):follow.append("Описать иной формат.")
 if m=="UNDECIDED":follow.append("Выбрать производственный метод.")
 if d==["UNDECIDED"]:follow.append("Указать платформу распространения.")
 if duration is None:follow.append("Указать длительность или зафиксировать TBD.")
 hybrid=bool(b.get("hybrid",False) or m in {"HYBRID","MIXED_MEDIA"})
 status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings or confidence<.8 else "READY_FOR_APPROVAL")
 decision=b.get("decision")
 approved=(isinstance(decision,dict) and decision.get("status")=="APPROVED"
           and isinstance(decision.get("approved_by"),str) and decision["approved_by"].strip()
           and valid_approval_timestamp(decision.get("approved_at")))
 if approved and status=="READY_FOR_APPROVAL":status="LOCKED"
 elif approved:warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
 return Result(ITEM_ID,VERSION,status,t,label,m,d,episodic,duration,episodes,seasons,hybrid,round(confidence,2),reasons,warnings,follow,True,decision if status=="LOCKED" else None)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 try:
  r=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(r,encoding="utf-8")
  else:print(r,end="")
  return 0 if json.loads(r)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
 except Exception as e:print(f"ERROR: {e}",file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
