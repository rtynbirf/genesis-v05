"""GEN-PROD-051: structured generation and comparison of initial creative ideas."""
from __future__ import annotations
import hashlib,json
from typing import Any
ITEM_ID="GEN-PROD-051"
def _s(v): return isinstance(v,str) and bool(v.strip())
def compile_ideas(data:dict[str,Any])->dict[str,Any]:
 errors=[];warnings=[]
 if not isinstance(data,dict): data={};errors.append("brief must be an object")
 for f in ("project_id","research_package_id","creative_brief","target_audience","prepared_on","facilitator_id"):
  if not _s(data.get(f)): errors.append(f"{f} is required")
 team=data.get("team_member_ids")
 if not isinstance(team,list) or not team or any(not _s(x) for x in team): errors.append("team_member_ids must be a non-empty string list");team=[]
 if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team")
 constraints=data.get("constraints",[])
 if not isinstance(constraints,list) or any(not _s(x) for x in constraints): errors.append("constraints must be a list of non-empty strings");constraints=[]
 ideas=data.get("ideas")
 if not isinstance(ideas,list) or not ideas: errors.append("ideas must be a non-empty list");ideas=[]
 seen=set()
 for i,idea in enumerate(ideas):
  if not isinstance(idea,dict): errors.append(f"ideas[{i}] must be an object");continue
  iid=idea.get("id")
  if not _s(iid): errors.append(f"ideas[{i}].id is required")
  elif iid in seen: errors.append(f"duplicate idea id: {iid}")
  else: seen.add(iid)
  for f in ("title","logline","core_premise","audience_appeal","visual_direction","feasibility_notes"):
   if not _s(idea.get(f)): errors.append(f"idea {iid}: {f} is required")
  if not isinstance(idea.get("risks"),list) or any(not _s(x) for x in idea.get("risks",[])): errors.append(f"idea {iid}: risks must be a string list")
  if not isinstance(idea.get("research_links",[]),list): errors.append(f"idea {iid}: research_links must be a list")
  if idea.get("status","candidate") not in {"candidate","shortlisted","rejected","selected"}: errors.append(f"idea {iid}: invalid status")
 if len(ideas)<3: warnings.append("fewer than three ideas: explore additional creative directions")
 if not any(isinstance(x,dict) and x.get("status")=="shortlisted" for x in ideas): warnings.append("no idea has been shortlisted")
 selection=data.get("selection",{})
 if not isinstance(selection,dict): selection={};errors.append("selection must be an object")
 selected=[x.get("id") for x in ideas if isinstance(x,dict) and x.get("status")=="selected"]
 if len(selected)>1: errors.append("at most one idea may be selected")
 if selected and selection.get("approved_by") not in team: errors.append("selected idea requires approval by a team member")
 if selected and not _s(selection.get("decision_ref")): errors.append("selected idea requires decision_ref")
 status="NEEDS_INPUT" if errors else "IDEAS_READY_FOR_REVIEW"
 if selected and not errors: status="IDEA_SELECTED"
 result={"item_id":ITEM_ID,"project_id":data.get("project_id"),"research_package_id":data.get("research_package_id"),"creative_brief":data.get("creative_brief"),"target_audience":data.get("target_audience"),"constraints":constraints,"ideas":ideas,"selection":selection,"status":status,"errors":errors,"warnings":warnings}
 result["idea_set_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def compile_dossier(data): return compile_ideas(data)
