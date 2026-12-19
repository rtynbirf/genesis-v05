#!/usr/bin/env python3
"""GEN-PROD-008: model subgenres and explicit multi-genre composition."""
from __future__ import annotations
import argparse,json,sys
from dataclasses import asdict,dataclass
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-008"
VERSION="1.0.0"
GENRES={"adventure","comedy","drama","fantasy","science_fiction","mystery","thriller","horror","documentary","educational","musical","romance","action","slice_of_life","experimental","other"}
@dataclass
class SubgenreDecision:
 item_id:str
 algorithm_version:str
 status:str
 primary_genre:str|None
 subgenres:list[str]
 genre_blend:list[dict[str,str]]
 blend_relationship:str|None
 audience_fit_rationale:str|None
 age_suitability_reviewed:bool
 confidence:float
 reasons:list[str]
 warnings:list[str]
 required_followups:list[str]
 requires_human_approval:bool=True
 decision:dict[str,Any]|None=None

def classify(brief:dict[str,Any])->SubgenreDecision:
 if not isinstance(brief,dict):raise ValueError("brief должен быть JSON-объектом")
 raw=brief.get("genre_composition")
 if raw is not None and not isinstance(raw,dict):raise ValueError("genre_composition должен быть объектом")
 raw=raw or {}
 primary=raw.get("primary_genre")
 if primary is not None and primary not in GENRES:raise ValueError("Недопустимый primary_genre")
 subs=raw.get("subgenres",[])
 if not isinstance(subs,list) or any(not isinstance(x,str) or not x.strip() for x in subs):raise ValueError("subgenres должен быть массивом непустых строк")
 subs=[x.strip() for x in subs]
 if len({x.casefold() for x in subs})!=len(subs):raise ValueError("Поджанры не должны повторяться")
 if primary and any(x.casefold()==primary.casefold() for x in subs):raise ValueError("Основной жанр не дублируется в поджанрах")
 blend=raw.get("genre_blend",[])
 if not isinstance(blend,list):raise ValueError("genre_blend должен быть массивом")
 clean=[]
 for i,item in enumerate(blend):
  if not isinstance(item,dict):raise ValueError(f"genre_blend[{i}] должен быть объектом")
  genre,role=item.get("genre"),item.get("role")
  if genre not in GENRES or genre==primary:raise ValueError(f"Некорректный жанр в genre_blend[{i}]")
  if role not in {"dominant_secondary","supporting","tonal_influence","episodic"}:raise ValueError(f"Некорректная роль жанра в genre_blend[{i}]")
  clean.append({"genre":genre,"role":role})
 if len({x["genre"] for x in clean})!=len(clean):raise ValueError("Жанры в сочетании не должны повторяться")
 rel=raw.get("blend_relationship")
 if rel is not None and (not isinstance(rel,str) or not rel.strip()):raise ValueError("blend_relationship должен быть непустой строкой")
 rationale=raw.get("audience_fit_rationale")
 if rationale is not None and (not isinstance(rationale,str) or not rationale.strip()):raise ValueError("audience_fit_rationale должен быть непустой строкой")
 reviewed=raw.get("age_suitability_reviewed",False)
 if not isinstance(reviewed,bool):raise ValueError("age_suitability_reviewed должен быть boolean")
 follow=[];warnings=[];reasons=[]
 if not primary:follow.append("Получить основной жанр из GEN-PROD-007.")
 if not rationale:follow.append("Обосновать соответствие поджанров и сочетания жанров целевой аудитории.")
 if (subs or clean) and not rel:follow.append("Описать, как поджанры и жанровые влияния сочетаются в повествовании.")
 if not reviewed:follow.append("Подтвердить проверку сочетания жанров на соответствие утверждённой возрастной группе.")
 if primary:reasons.append("Основной жанр сохранён как неизменная опора GEN-PROD-007; поджанры и влияния описаны отдельно.")
 if len(clean)>2:warnings.append("Много жанровых влияний: проверить цельность тона и отсутствие конкурирующих обещаний зрителю.")
 if any(x["genre"] in {"horror","thriller"} for x in clean):warnings.append("Интенсивные жанровые влияния требуют проверки возрастной уместности, напряжения и эмоциональной нагрузки.")
 status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
 approval=raw.get("decision")
 approved=isinstance(approval,dict) and approval.get("status")=="APPROVED" and isinstance(approval.get("approved_by"),str) and approval["approved_by"].strip() and isinstance(approval.get("approved_at"),str) and approval["approved_at"].strip()
 if approved and status=="READY_FOR_APPROVAL":status="LOCKED"
 elif approved:warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
 return SubgenreDecision(ITEM_ID,VERSION,status,primary,subs,clean,rel.strip() if rel else None,rationale.strip() if rationale else None,reviewed,1.0 if primary and rationale and reviewed else 0.0,reasons,warnings,follow,True,approval if status=="LOCKED" else None)

def main()->int:
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 try:
  result=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(result,encoding="utf-8")
  else:print(result,end="")
  return 0 if json.loads(result)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
 except Exception as e:print("ERROR: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
