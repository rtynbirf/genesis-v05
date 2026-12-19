#!/usr/bin/env python3
"""GEN-PROD-009: define and validate the artistic concept as a coherent creative north star."""
from __future__ import annotations
import argparse,json,sys
from dataclasses import asdict,dataclass
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-009"; VERSION="1.0.0"
FIELDS=("core_idea","world_and_setting","visual_language","narrative_approach","character_and_performance_principles","tone_and_atmosphere","originality_and_differentiation","references_and_transformations","audience_experience")
@dataclass
class ArtisticConceptDecision:
 item_id:str
 algorithm_version:str
 status:str
 concept_title:str|None
 concept_statement:str|None
 components:dict[str,str]
 coherence_rationale:str|None
 genre_alignment:str|None
 audience_alignment:str|None
 originality_reviewed:bool
 reference_rights_reviewed:bool
 confidence:float
 reasons:list[str]
 warnings:list[str]
 required_followups:list[str]
 requires_human_approval:bool=True
 decision:dict[str,Any]|None=None

def classify(brief:dict[str,Any])->ArtisticConceptDecision:
 if not isinstance(brief,dict):raise ValueError("brief должен быть JSON-объектом")
 raw=brief.get("artistic_concept")
 if raw is not None and not isinstance(raw,dict):raise ValueError("artistic_concept должен быть объектом")
 raw=raw or {}
 title=raw.get("concept_title")
 statement=raw.get("concept_statement")
 for k,v in (("concept_title",title),("concept_statement",statement)):
  if v is not None and (not isinstance(v,str) or not v.strip()):raise ValueError(k+" должен быть непустой строкой")
 components={}
 for k in FIELDS:
  v=raw.get(k)
  if v is not None and (not isinstance(v,str) or not v.strip()):raise ValueError(k+" должен быть непустой строкой")
  components[k]=v.strip() if v else ""
 coherence=raw.get("coherence_rationale"); genre=raw.get("genre_alignment"); audience=raw.get("audience_alignment")
 for k,v in (("coherence_rationale",coherence),("genre_alignment",genre),("audience_alignment",audience)):
  if v is not None and (not isinstance(v,str) or not v.strip()):raise ValueError(k+" должен быть непустой строкой")
 originality=raw.get("originality_reviewed",False); rights=raw.get("reference_rights_reviewed",False)
 if not isinstance(originality,bool) or not isinstance(rights,bool):raise ValueError("Флаги проверок должны быть boolean")
 follow=[];warnings=[];reasons=[]
 if not title:follow.append("Дать художественной концепции рабочее название.")
 if not statement:follow.append("Сформулировать концепцию в одном ясном тезисе.")
 for k in FIELDS:
  if not components[k]:follow.append("Заполнить компонент художественной концепции: "+k+".")
 if not coherence:follow.append("Объяснить, как все компоненты образуют единое художественное целое.")
 if not genre:follow.append("Проверить соответствие жанру и поджанрам GEN-PROD-007/008.")
 if not audience:follow.append("Проверить соответствие целевой и возрастной аудитории.")
 if not originality:follow.append("Провести проверку самостоятельности и отличимости концепции.")
 if not rights:follow.append("Проверить права и условия использования референсов; описать трансформацию, а не копирование.")
 if title and statement:reasons.append("Зафиксировано единое творческое ядро, которое связывает дальнейшие сценарные и визуальные решения.")
 if len([v for v in components.values() if v])>=6 and not coherence:warnings.append("Компоненты заполнены, но их взаимная согласованность не обоснована.")
 status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
 approval=raw.get("decision")
 approved=isinstance(approval,dict) and approval.get("status")=="APPROVED" and isinstance(approval.get("approved_by"),str) and approval["approved_by"].strip() and isinstance(approval.get("approved_at"),str) and approval["approved_at"].strip()
 if approved and status=="READY_FOR_APPROVAL":status="LOCKED"
 elif approved:warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
 return ArtisticConceptDecision(ITEM_ID,VERSION,status,title.strip() if title else None,statement.strip() if statement else None,components,coherence.strip() if coherence else None,genre.strip() if genre else None,audience.strip() if audience else None,originality,rights,1.0 if title and statement and all(components.values()) else 0.0,reasons,warnings,follow,True,approval if status=="LOCKED" else None)

def main()->int:
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 try:
  result=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(result,encoding="utf-8")
  else:print(result,end="")
  return 0 if json.loads(result)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
 except Exception as e:print("ERROR: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
