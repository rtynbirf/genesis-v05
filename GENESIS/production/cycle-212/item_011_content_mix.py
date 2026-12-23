#!/usr/bin/env python3
"""GEN-PROD-011: define and validate the educational, entertainment and informational mix."""
import argparse,json,sys
from dataclasses import asdict,dataclass
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-011";VERSION="1.0.0"
PILLARS={"educational","entertainment","informational"}
@dataclass
class ContentMixDecision:
 item_id:str
 algorithm_version:str
 status:str
 primary_pillar:str|None
 secondary_pillars:list[str]
 learning_outcomes:list[str]
 information_sources:list[str]
 entertainment_promise:str|None
 integration_rationale:str|None
 audience_fit_reviewed:bool
 factual_accuracy_reviewed:bool
 assessment_method:str|None
 reasons:list[str]
 warnings:list[str]
 required_followups:list[str]
 requires_human_approval:bool=True
 decision:dict[str,Any]|None=None
def classify(brief:dict[str,Any])->ContentMixDecision:
 if not isinstance(brief,dict):raise ValueError("brief должен быть JSON-объектом")
 raw=brief.get("content_mix",{})
 if not isinstance(raw,dict):raise ValueError("content_mix должен быть объектом")
 primary=raw.get("primary_pillar")
 if primary is not None and primary not in PILLARS:raise ValueError("Недопустимый primary_pillar")
 secondary=raw.get("secondary_pillars",[])
 if not isinstance(secondary,list) or any(x not in PILLARS for x in secondary):raise ValueError("secondary_pillars должен содержать допустимые составляющие")
 if len(set(secondary))!=len(secondary) or primary in secondary:raise ValueError("Составляющие не должны повторяться")
 outcomes=raw.get("learning_outcomes",[]);sources=raw.get("information_sources",[])
 for key,val in (("learning_outcomes",outcomes),("information_sources",sources)):
  if not isinstance(val,list) or any(not isinstance(x,str) or not x.strip() for x in val):raise ValueError(key+" должен быть массивом непустых строк")
 def optstr(k):
  v=raw.get(k)
  if v is not None and (not isinstance(v,str) or not v.strip()):raise ValueError(k+" должен быть непустой строкой")
  return v.strip() if v else None
 promise=optstr("entertainment_promise");integration=optstr("integration_rationale");assessment=optstr("assessment_method")
 flags=[]
 for k in ("audience_fit_reviewed","factual_accuracy_reviewed"):
  v=raw.get(k,False)
  if not isinstance(v,bool):raise ValueError(k+" должен быть boolean")
  flags.append(v)
 audience,factual=flags;follow=[];warnings=[];reasons=[]
 if not primary:follow.append("Выбрать главную составляющую: educational, entertainment или informational.")
 if primary=="educational" and not outcomes:follow.append("Определить конкретные образовательные результаты обучения.")
 if primary=="informational" and not sources:follow.append("Указать проверяемые источники информации.")
 if "educational" in secondary and not outcomes:follow.append("Описать измеримые образовательные результаты.")
 if "informational" in secondary and not sources:follow.append("Указать источники фактической информации.")
 if not promise:follow.append("Сформулировать обещание зрителю и ценность просмотра.")
 if not integration:follow.append("Объяснить, как составляющие интегрированы в единое произведение, а не конкурируют.")
 if not audience:follow.append("Проверить соответствие состава целевой и возрастной аудитории.")
 if ("informational" in ([primary] if primary else [])+secondary or "educational" in ([primary] if primary else [])+secondary) and not factual:follow.append("Провести проверку фактической точности и источников.")
 if not assessment:follow.append("Определить метод оценки достижения заявленной цели.")
 if len(secondary)>2:warnings.append("Много вторичных составляющих: проверить фокус и отсутствие перегрузки.")
 if primary=="educational" and not outcomes:warnings.append("Образовательное обещание без измеримых результатов.")
 if primary:reasons.append("Главная составляющая отделена от дополнительных и может управлять творческими решениями.")
 status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
 approval=raw.get("decision");ok=isinstance(approval,dict) and approval.get("status")=="APPROVED" and isinstance(approval.get("approved_by"),str) and approval["approved_by"].strip() and isinstance(approval.get("approved_at"),str) and approval["approved_at"].strip()
 if ok and status=="READY_FOR_APPROVAL":status="LOCKED"
 elif ok:warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
 return ContentMixDecision(ITEM_ID,VERSION,status,primary,secondary,outcomes,sources,promise,integration,audience,factual,assessment,reasons,warnings,follow,True,approval if status=="LOCKED" else None)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 try:
  s=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(s,encoding="utf-8")
  else:print(s,end="")
  return 0 if json.loads(s)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
 except Exception as e:print("ERROR: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
