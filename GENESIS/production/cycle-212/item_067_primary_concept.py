"""GEN-PROD-067: evidence-based selection of the primary creative concept."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID="GEN-PROD-067"
CRITERIA=("creative_strength","audience_fit","dramatic_potential","visual_potential","production_feasibility","distinctiveness","strategic_fit")
CHECKS=("candidate_set_complete","evaluation_evidence_reviewed","weights_approved","risks_and_constraints_reviewed","selection_rationale_documented")

def select_primary_concept(data: dict[str, Any]) -> dict[str, Any]:
    errors=[]; warnings=[]
    if not isinstance(data,dict): data={}; errors.append("input must be an object")
    for k in ("project_id","work_title","selection_round_id","facilitator_id","prepared_on"):
        if not isinstance(data.get(k),str) or not data[k].strip(): errors.append(f"{k} is required")
    team=data.get("team_member_ids")
    if not isinstance(team,list) or not team or any(not isinstance(x,str) or not x.strip() for x in team):
        errors.append("team_member_ids must be a non-empty list"); team=[]
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    candidates=data.get("candidates")
    if not isinstance(candidates,list) or len(candidates)<2: errors.append("at least two candidates are required"); candidates=[]
    ids=[]
    for i,c in enumerate(candidates):
        if not isinstance(c,dict): errors.append(f"candidates[{i}] must be an object"); continue
        for k in ("concept_id","title","logline","owner_id"):
            if not isinstance(c.get(k),str) or not c[k].strip(): errors.append(f"candidates[{i}].{k} is required")
        if c.get("concept_id"): ids.append(c["concept_id"])
        if c.get("owner_id") and c["owner_id"] not in team: errors.append(f"candidates[{i}].owner_id must belong to team")
    if len(set(ids))!=len(ids): errors.append("concept_id values must be unique")
    weights=data.get("weights")
    if not isinstance(weights,dict): errors.append("weights must be an object"); weights={}
    valid_weights={}
    for k in CRITERIA:
        v=weights.get(k)
        if not isinstance(v,(int,float)) or isinstance(v,bool) or v<0: errors.append(f"weights.{k} must be a non-negative number")
        else: valid_weights[k]=float(v)
    if len(valid_weights)==len(CRITERIA) and sum(valid_weights.values())<=0: errors.append("at least one criterion weight must be positive")
    evaluations=data.get("evaluations")
    if not isinstance(evaluations,list): errors.append("evaluations must be a list"); evaluations=[]
    scored={}
    seen=set()
    for i,e in enumerate(evaluations):
        if not isinstance(e,dict): errors.append(f"evaluations[{i}] must be an object"); continue
        cid=e.get("concept_id")
        if cid not in ids: errors.append(f"evaluations[{i}].concept_id is not a candidate"); continue
        if cid in seen: errors.append(f"duplicate evaluation for {cid}")
        seen.add(cid)
        ratings=e.get("ratings")
        if not isinstance(ratings,dict): errors.append(f"evaluations[{i}].ratings must be an object"); continue
        row_scores={}
        for k in CRITERIA:
            r=ratings.get(k)
            if not isinstance(r,dict): errors.append(f"evaluations[{i}].ratings.{k} must be an object"); continue
            s=r.get("score")
            if not isinstance(s,int) or isinstance(s,bool) or not 1<=s<=5: errors.append(f"evaluations[{i}].ratings.{k}.score must be 1..5")
            else: row_scores[k]=s
            if not isinstance(r.get("rationale"),str) or not r["rationale"].strip(): errors.append(f"evaluations[{i}].ratings.{k}.rationale is required")
            refs=r.get("evidence_refs")
            if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs): errors.append(f"evaluations[{i}].ratings.{k}.evidence_refs required")
        if len(row_scores)==len(CRITERIA) and len(valid_weights)==len(CRITERIA) and sum(valid_weights.values())>0:
            total=sum(valid_weights[k]*row_scores[k] for k in CRITERIA)/sum(valid_weights.values())
            scored[cid]=round(total,4)
    if set(ids)!=seen: errors.append("every candidate must have exactly one evaluation")
    checks=data.get("validation_checks")
    if not isinstance(checks,dict): errors.append("validation_checks must be an object"); checks={}
    for k in CHECKS:
        if checks.get(k) not in {"pass","revise","not_assessed"}: errors.append(f"validation_checks.{k} must be pass, revise or not_assessed")
    risks=data.get("risks_and_constraints")
    if not isinstance(risks,list) or not risks or any(not isinstance(x,str) or not x.strip() for x in risks): errors.append("risks_and_constraints must be a non-empty list")
    decision=data.get("decision",{})
    if not isinstance(decision,dict): errors.append("decision must be an object"); decision={}
    ranked=sorted(scored.items(),key=lambda x:(-x[1],x[0]))
    proposed=ranked[0][0] if ranked else None
    if len(ranked)>1 and ranked[0][1]==ranked[1][1]: warnings.append("top candidates are tied; explicit creative judgement required")
    if len(ranked)>1 and ranked[0][1]-ranked[1][1]<0.25: warnings.append("top candidates are closely scored; compare qualitative trade-offs")
    ready=not errors and all(checks.get(k)=="pass" for k in CHECKS) and len(scored)==len(candidates)
    approved=decision.get("approved") is True and decision.get("approved_by") in team and decision.get("selected_concept_id")==proposed and isinstance(decision.get("decision_ref"),str) and bool(decision["decision_ref"].strip())
    result={"item_id":ITEM_ID,"project_id":data.get("project_id"),"work_title":data.get("work_title"),"selection_round_id":data.get("selection_round_id"),"candidate_scores":scored,"ranking":[{"concept_id":k,"weighted_score":v} for k,v in ranked],"proposed_primary_concept_id":proposed,"weights":weights,"evaluations":evaluations,"risks_and_constraints":risks if isinstance(risks,list) else [],"validation_checks":checks,"decision":decision,"status":"NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT","errors":errors,"warnings":warnings}
    result["selection_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return result

def compile_dossier(data:dict[str,Any])->dict[str,Any]:
    return select_primary_concept(data)
