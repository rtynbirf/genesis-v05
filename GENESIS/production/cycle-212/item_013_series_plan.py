#!/usr/bin/env python3
"""GEN-PROD-013: plan and validate series season and episode counts."""
import argparse,json,sys
from dataclasses import asdict,dataclass
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-013";VERSION="1.0.0"
@dataclass
class SeriesPlanDecision:
 item_id:str
 algorithm_version:str
 status:str
 is_series:bool
 season_count:int|None
 episodes_per_season:list[dict[str,Any]]
 total_episode_count:int
 target_episode_runtime_seconds:int|None
 season_arcs_defined:bool
 episode_structure_defined:bool
 release_strategy:str|None
 rationale:str|None
 audience_and_platform_reviewed:bool
 continuity_reviewed:bool
 reasons:list[str]
 warnings:list[str]
 required_followups:list[str]
 requires_human_approval:bool=True
 decision:dict[str,Any]|None=None
def classify(brief:dict[str,Any])->SeriesPlanDecision:
 if not isinstance(brief,dict):raise ValueError("brief должен быть JSON-объектом")
 raw=brief.get("series_plan",{})
 if not isinstance(raw,dict):raise ValueError("series_plan должен быть объектом")
 is_series=raw.get("is_series")
 if not isinstance(is_series,bool):raise ValueError("is_series должен быть boolean")
 def posint(k,required=False):
  v=raw.get(k)
  if v is None:
   if required: return None
   return None
  if isinstance(v,bool) or not isinstance(v,int) or v<=0:raise ValueError(k+" должен быть положительным целым числом")
  return v
 seasons=posint("season_count",is_series)
 runtime=posint("target_episode_runtime_seconds")
 episodes=raw.get("episodes_per_season",[])
 if not isinstance(episodes,list):raise ValueError("episodes_per_season должен быть массивом")
 clean=[];total=0
 for i,e in enumerate(episodes):
  if not isinstance(e,dict):raise ValueError(f"episodes_per_season[{i}] должен быть объектом")
  n,count=e.get("season"),e.get("episode_count")
  if isinstance(n,bool) or not isinstance(n,int) or n<=0:raise ValueError(f"episodes_per_season[{i}].season должен быть положительным целым")
  if isinstance(count,bool) or not isinstance(count,int) or count<=0:raise ValueError(f"episodes_per_season[{i}].episode_count должен быть положительным целым")
  if n in [x["season"] for x in clean]:raise ValueError("Номер сезона повторяется")
  total+=count;clean.append({"season":n,"episode_count":count})
 if clean and sorted(x["season"] for x in clean)!=list(range(1,len(clean)+1)):raise ValueError("Нумерация сезонов должна быть непрерывной с 1")
 if seasons is not None and clean and len(clean)!=seasons:raise ValueError("Число описанных сезонов не совпадает с season_count")
 arcs=raw.get("season_arcs_defined",False);structure=raw.get("episode_structure_defined",False)
 audience=raw.get("audience_and_platform_reviewed",False);continuity=raw.get("continuity_reviewed",False)
 for k,v in (("season_arcs_defined",arcs),("episode_structure_defined",structure),("audience_and_platform_reviewed",audience),("continuity_reviewed",continuity)):
  if not isinstance(v,bool):raise ValueError(k+" должен быть boolean")
 release=raw.get("release_strategy");rationale=raw.get("rationale")
 for k,v in (("release_strategy",release),("rationale",rationale)):
  if v is not None and (not isinstance(v,str) or not v.strip()):raise ValueError(k+" должен быть непустой строкой")
 follow=[];warnings=[];reasons=[]
 if not is_series:
  if any((seasons,clean,arcs,structure)):warnings.append("Для несериального произведения обнаружены сериализованные параметры; проверьте тип проекта.")
  status="NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL"
 else:
  if seasons is None:follow.append("Определить количество сезонов.")
  if not clean:follow.append("Определить количество эпизодов для каждого сезона.")
  if seasons is not None and len(clean)!=seasons:follow.append("Заполнить структуру всех сезонов.")
  if not arcs:follow.append("Разработать и проверить сквозную и сезонные драматургические дуги.")
  if not structure:follow.append("Определить структуру эпизода и его самостоятельную ценность внутри сезона.")
  if not runtime:follow.append("Задать целевую длительность эпизода.")
  if not release:follow.append("Определить стратегию выпуска: поэпизодно, пакетами или целым сезоном.")
  if not rationale:follow.append("Обосновать количество сезонов и эпизодов содержанием, а не только производственной квотой.")
  if not audience:follow.append("Проверить формат и объём сериала относительно аудитории и платформы.")
  if not continuity:follow.append("Проверить непрерывность персонажей, мира, хронологии и развития между эпизодами.")
  if seasons and seasons>8:warnings.append("Длинная многосезонная структура: проверить устойчивость истории и реальную производственную обеспеченность.")
  if total and seasons and total<seasons:warnings.append("В среднем менее одного эпизода на сезон: проверить структуру плана.")
  status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
 if is_series and seasons:reasons.append("Количество сезонов и эпизодов задано структурно, допускает планирование производства и выпуска.")
 approval=raw.get("decision");ok=isinstance(approval,dict) and approval.get("status")=="APPROVED" and isinstance(approval.get("approved_by"),str) and approval["approved_by"].strip() and isinstance(approval.get("approved_at"),str) and approval["approved_at"].strip()
 if ok and status=="READY_FOR_APPROVAL":status="LOCKED"
 elif ok:warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
 return SeriesPlanDecision(ITEM_ID,VERSION,status,is_series,seasons,clean,total,runtime,arcs,structure,release.strip() if release else None,rationale.strip() if rationale else None,audience,continuity,reasons,warnings,follow,True,approval if status=="LOCKED" else None)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 try:
  s=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(s,encoding="utf-8")
  else:print(s,end="")
  return 0 if json.loads(s)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
 except Exception as e:print("ERROR: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
