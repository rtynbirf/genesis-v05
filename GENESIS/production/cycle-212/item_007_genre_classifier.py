#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-007: classify the primary genre and validate its narrative contract."""
from __future__ import annotations
import argparse,json,sys
from dataclasses import asdict,dataclass
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-007"
VERSION="1.0.0"
GENRES={"adventure","comedy","drama","fantasy","science_fiction","mystery","thriller","horror","documentary","educational","musical","romance","action","slice_of_life","experimental","other"}
@dataclass
class GenreDecision:
 item_id:str
 algorithm_version:str
 status:str
 primary_genre:str|None
 genre_description:str|None
 narrative_promise:str|None
 audience_fit_rationale:str|None
 content_tone:str|None
 confidence:float
 reasons:list[str]
 warnings:list[str]
 required_followups:list[str]
 requires_human_approval:bool=True
 decision:dict[str,Any]|None=None

def classify(brief:dict[str,Any])->GenreDecision:
 if not isinstance(brief,dict):raise ValueError("brief должен быть JSON-объектом")
 raw=brief.get("genre")
 if raw is not None and not isinstance(raw,dict):raise ValueError("genre должен быть объектом")
 raw=raw or {}
 genre=raw.get("primary_genre")
 if genre is not None and genre not in GENRES:raise ValueError("Недопустимый primary_genre: "+str(genre))
 fields={}
 for k in ("genre_description","narrative_promise","audience_fit_rationale","content_tone"):
  v=raw.get(k)
  if v is not None and (not isinstance(v,str) or not v.strip()):raise ValueError(k+" должен быть непустой строкой")
  fields[k]=v.strip() if v else None
 follow=[];warnings=[];reasons=[]
 if not genre:follow.append("Выбрать один основной жанр произведения.")
 for k,label in (("genre_description","описание жанровых признаков"),("narrative_promise","обещание зрителю и ожидаемый опыт"),("audience_fit_rationale","соответствие целевой аудитории")):
  if not fields[k]:follow.append("Зафиксировать "+label+".")
 if genre:reasons.append("Основной жанр задан явно; классификатор не выводит жанр автоматически из темы или платформы.")
 if genre=="horror" and fields["content_tone"]!="EXPLICITLY_APPROVED_FOR_AGE_GROUP":warnings.append("Жанр ужасов требует отдельной проверки возрастной уместности и безопасности.")
 if genre=="thriller" and fields["content_tone"]!="EXPLICITLY_APPROVED_FOR_AGE_GROUP":warnings.append("Триллер требует проверки интенсивности напряжения и соответствия возрастной группе.")
 status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
 approval=raw.get("decision")
 approved=(isinstance(approval,dict) and approval.get("status")=="APPROVED" and isinstance(approval.get("approved_by"),str) and approval["approved_by"].strip() and isinstance(approval.get("approved_at"),str) and approval["approved_at"].strip())
 if approved and status=="READY_FOR_APPROVAL":status="LOCKED"
 elif approved:warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
 return GenreDecision(ITEM_ID,VERSION,status,genre,fields["genre_description"],fields["narrative_promise"],fields["audience_fit_rationale"],fields["content_tone"],1.0 if genre and fields["narrative_promise"] else 0.0,reasons,warnings,follow,True,approval if status=="LOCKED" else None)

def main()->int:
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 try:
  result=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(result,encoding="utf-8")
  else:print(result,end="")
  return 0 if json.loads(result)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
 except Exception as e:print("ERROR: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
