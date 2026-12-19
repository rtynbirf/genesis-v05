#!/usr/bin/env python3
"""GEN-PROD-012: calculate and validate target runtime and editorial duration."""
import argparse,json,sys
from dataclasses import asdict,dataclass
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-012";VERSION="1.0.0"
@dataclass
class RuntimeDecision:
 item_id:str
 algorithm_version:str
 status:str
 target_seconds:int|None
 minimum_seconds:int|None
 maximum_seconds:int|None
 tolerance_seconds:int|None
 frame_rate:float|None
 planned_segments:list[dict[str,Any]]
 planned_total_seconds:int|None
 difference_seconds:int|None
 runtime_basis:str|None
 platform_constraints_reviewed:bool
 pacing_reviewed:bool
 reasons:list[str]
 warnings:list[str]
 required_followups:list[str]
 requires_human_approval:bool=True
 decision:dict[str,Any]|None=None
def classify(brief:dict[str,Any])->RuntimeDecision:
 if not isinstance(brief,dict):raise ValueError("brief должен быть JSON-объектом")
 raw=brief.get("runtime",{})
 if not isinstance(raw,dict):raise ValueError("runtime должен быть объектом")
 def integer(k,required=False):
  v=raw.get(k)
  if v is None:
   if required:return None
   return None
  if isinstance(v,bool) or not isinstance(v,int) or v<=0:raise ValueError(k+" должен быть положительным целым числом секунд")
  return v
 target=integer("target_seconds",True);minimum=integer("minimum_seconds");maximum=integer("maximum_seconds");tol=integer("tolerance_seconds")
 fps=raw.get("frame_rate")
 if fps is not None and (isinstance(fps,bool) or not isinstance(fps,(int,float)) or fps<=0):raise ValueError("frame_rate должен быть положительным числом")
 seg=raw.get("planned_segments",[])
 if not isinstance(seg,list):raise ValueError("planned_segments должен быть массивом")
 clean=[];total=0
 for i,s in enumerate(seg):
  if not isinstance(s,dict):raise ValueError(f"planned_segments[{i}] должен быть объектом")
  name,duration=s.get("name"),s.get("duration_seconds")
  if not isinstance(name,str) or not name.strip():raise ValueError(f"planned_segments[{i}].name обязателен")
  if isinstance(duration,bool) or not isinstance(duration,int) or duration<=0:raise ValueError(f"planned_segments[{i}].duration_seconds должен быть положительным целым")
  total+=duration;clean.append({"name":name.strip(),"duration_seconds":duration})
 basis=raw.get("runtime_basis")
 if basis is not None and (not isinstance(basis,str) or not basis.strip()):raise ValueError("runtime_basis должен быть непустой строкой")
 flags=[]
 for k in ("platform_constraints_reviewed","pacing_reviewed"):
  v=raw.get(k,False)
  if not isinstance(v,bool):raise ValueError(k+" должен быть boolean")
  flags.append(v)
 platform,pacing=flags;follow=[];warnings=[];reasons=[]
 if target is None:follow.append("Задать целевую продолжительность в секундах.")
 if not basis:follow.append("Обосновать длительность с учётом формата, содержания и привычек аудитории.")
 if not platform:follow.append("Проверить ограничения платформы и формата доставки.")
 if not pacing:follow.append("Проверить темп и достаточность времени для раскрытия материала.")
 if not clean:follow.append("Составить предварительный хронометраж сегментов, включая заставку, титры и финал.")
 if minimum is not None and maximum is not None and minimum>maximum:raise ValueError("minimum_seconds не может превышать maximum_seconds")
 if target is not None and minimum is not None and target<minimum:warnings.append("Целевая длительность ниже утверждаемого минимума.")
 if target is not None and maximum is not None and target>maximum:warnings.append("Целевая длительность выше утверждаемого максимума.")
 diff=total-target if target is not None and clean else None
 if diff is not None and tol is not None and abs(diff)>tol:warnings.append(f"Сумма сегментов отличается от целевой длительности на {diff} секунд; превышен допуск.")
 if diff is not None and tol is None and diff!=0:warnings.append(f"Сумма сегментов отличается от цели на {diff} секунд; задайте допустимый допуск.")
 if target:reasons.append("Целевой хронометраж выражен в секундах, что позволяет автоматически проверять монтажную сборку.")
 status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
 approval=raw.get("decision");ok=isinstance(approval,dict) and approval.get("status")=="APPROVED" and isinstance(approval.get("approved_by"),str) and approval["approved_by"].strip() and isinstance(approval.get("approved_at"),str) and approval["approved_at"].strip()
 if ok and status=="READY_FOR_APPROVAL":status="LOCKED"
 elif ok:warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
 return RuntimeDecision(ITEM_ID,VERSION,status,target,minimum,maximum,tol,float(fps) if fps is not None else None,clean,total if clean else None,diff,basis.strip() if basis else None,platform,pacing,reasons,warnings,follow,True,approval if status=="LOCKED" else None)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 try:
  s=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(s,encoding="utf-8")
  else:print(s,end="")
  return 0 if json.loads(s)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
 except Exception as e:print("ERROR: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
