#!/usr/bin/env python3
"""GEN-PROD-010: translate intended audience emotions into testable story and production requirements."""
from __future__ import annotations
import argparse,json,sys
from dataclasses import asdict,dataclass
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-010"; VERSION="1.0.0"
EMOTIONS={"joy","wonder","curiosity","empathy","hope","sadness","fear","suspense","surprise","calm","inspiration","amusement","belonging","confidence","reflection","other"}
@dataclass
class EmotionalImpactDecision:
 item_id:str
 algorithm_version:str
 status:str
 primary_emotional_goal:str|None
 secondary_emotions:list[str]
 emotional_journey:list[dict[str,str]]
 intended_audience_response:str|None
 age_suitability_reviewed:bool
 intensity_reviewed:bool
 accessibility_reviewed:bool
 measurement_plan:str|None
 confidence:float
 reasons:list[str]
 warnings:list[str]
 required_followups:list[str]
 requires_human_approval:bool=True
 decision:dict[str,Any]|None=None

def classify(brief:dict[str,Any])->EmotionalImpactDecision:
 if not isinstance(brief,dict):raise ValueError("brief должен быть JSON-объектом")
 raw=brief.get("emotional_impact")
 if raw is not None and not isinstance(raw,dict):raise ValueError("emotional_impact должен быть объектом")
 raw=raw or {}
 primary=raw.get("primary_emotional_goal")
 if primary is not None and primary not in EMOTIONS:raise ValueError("Недопустимая primary_emotional_goal")
 secondary=raw.get("secondary_emotions",[])
 if not isinstance(secondary,list) or any(x not in EMOTIONS for x in secondary):raise ValueError("secondary_emotions должен содержать допустимые эмоции")
 if len(set(secondary))!=len(secondary):raise ValueError("secondary_emotions не должны повторяться")
 if primary in secondary:raise ValueError("Основная эмоция не должна повторяться среди дополнительных")
 journey=raw.get("emotional_journey",[])
 if not isinstance(journey,list):raise ValueError("emotional_journey должен быть массивом")
 clean=[]
 for i,step in enumerate(journey):
  if not isinstance(step,dict):raise ValueError(f"emotional_journey[{i}] должен быть объектом")
  phase,emotion,trigger=step.get("phase"),step.get("emotion"),step.get("story_trigger")
  if not all(isinstance(x,str) and x.strip() for x in (phase,emotion,trigger)):raise ValueError(f"emotional_journey[{i}]: нужны phase, emotion и story_trigger")
  if emotion not in EMOTIONS:raise ValueError(f"Недопустимая эмоция в emotional_journey[{i}]")
  clean.append({"phase":phase.strip(),"emotion":emotion,"story_trigger":trigger.strip()})
 if len({x["phase"].casefold() for x in clean})!=len(clean):raise ValueError("Фазы эмоциональной дуги не должны повторяться")
 response=raw.get("intended_audience_response"); plan=raw.get("measurement_plan")
 for k,v in (("intended_audience_response",response),("measurement_plan",plan)):
  if v is not None and (not isinstance(v,str) or not v.strip()):raise ValueError(k+" должен быть непустой строкой")
 flags=[]
 for k in ("age_suitability_reviewed","intensity_reviewed","accessibility_reviewed"):
  v=raw.get(k,False)
  if not isinstance(v,bool):raise ValueError(k+" должен быть boolean")
  flags.append(v)
 age,intensity,accessibility=flags
 follow=[];warnings=[];reasons=[]
 if not primary:follow.append("Определить одну основную эмоцию, которую произведение должно вызвать у зрителя.")
 if not clean:follow.append("Описать эмоциональную дугу по фазам истории с конкретными сюжетными триггерами.")
 if not response:follow.append("Описать ожидаемую реакцию аудитории и желаемое послевкусие.")
 if not age:follow.append("Проверить эмоциональное воздействие на соответствие целевой возрастной группе.")
 if not intensity:follow.append("Оценить интенсивность и длительность сильных эмоциональных состояний, включая страх и напряжение.")
 if not accessibility:follow.append("Проверить, что эмоциональные сигналы понятны и доступны аудитории с разными особенностями восприятия.")
 if not plan:follow.append("Определить способ проверки результата: экспертный просмотр, тестовая аудитория, опрос или наблюдаемые критерии.")
 if primary:reasons.append("Основная эмоция задана явно и отделена от дополнительных эмоциональных оттенков.")
 if any(x["emotion"] in {"fear","sadness","suspense"} for x in clean) and not intensity:warnings.append("Сильные эмоциональные состояния требуют отдельной проверки интенсивности и восстановления эмоционального комфорта.")
 if len(clean)>8:warnings.append("Слишком много фаз эмоциональной дуги: проверить читаемость и приоритеты.")
 status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
 approval=raw.get("decision")
 approved=isinstance(approval,dict) and approval.get("status")=="APPROVED" and isinstance(approval.get("approved_by"),str) and approval["approved_by"].strip() and isinstance(approval.get("approved_at"),str) and approval["approved_at"].strip()
 if approved and status=="READY_FOR_APPROVAL":status="LOCKED"
 elif approved:warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
 return EmotionalImpactDecision(ITEM_ID,VERSION,status,primary,secondary,clean,response.strip() if response else None,age,intensity,accessibility,plan.strip() if plan else None,1.0 if primary and clean and response else 0.0,reasons,warnings,follow,True,approval if status=="LOCKED" else None)

def main()->int:
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 try:
  result=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(result,encoding="utf-8")
  else:print(result,end="")
  return 0 if json.loads(result)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
 except Exception as e:print("ERROR: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
