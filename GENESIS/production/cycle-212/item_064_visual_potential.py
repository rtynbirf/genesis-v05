#!/usr/bin/env python3
"""GEN-PROD-064: evidence-backed visual potential assessment linked to a GEN-PROD-060 variant."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path

ITEM_ID="GEN-PROD-064"
CRITERIA=("visual_identity","style_coherence","visual_storytelling","character_environment_design","color_and_composition","recognizability","animation_realizability")
CHECKS=("visual_references_reviewed","style_direction_defined","design_language_reviewed","production_constraints_assessed","visual_risks_reviewed")
PACKAGE_FIELDS={"item_id","project_id","upstream_synopsis_sha256","source_synopsis_title","variant_brief","variant_count","variants","comparison_dimensions","author","independent_reviewer","selection_status","approval_status","review_gates","guardrails","variants_sha256"}
VARIANT_FIELDS={"variant_id","working_title","core_premise","central_idea","theme_expression","protagonist","protagonist_goal","opposing_force","central_conflict","world_and_setting","distinctive_mechanism","emotional_promise","visual_promise","logline","story_direction","ending_direction","tradeoffs","departure_from_source"}
BRIEF_FIELDS={"creative_goal","non_negotiable_elements","permitted_change_space","target_audience","format","constraints","variant_count_rationale"}
EVIDENCE_FIELDS={"evidence_id","kind","source","description","status","limitations"}
EVIDENCE_KINDS={"VISUAL_REFERENCE","DESIGN_TARGET","VISUAL_SCENE","STYLE_REVIEW","PRODUCTION_ESTIMATE","ACCESSIBILITY_REVIEW","OTHER"}
EVIDENCE_STATUSES={"OBSERVED","INFERRED","ASSUMED","UNKNOWN","SYNTHETIC"}
DIRECTION_FIELDS={"style_description","visual_world","palette_direction","composition_principles","reference_summary"}
TARGET_FIELDS={"target_id","target_type","visual_description","design_evidence_ref"}
SCENE_FIELDS={"scene_id","dramatic_purpose","visual_action","audience_read","visual_evidence_ref"}
RATING_FIELDS={"score","rationale","evidence_refs","confidence","limitations"}
DECISION_FIELDS={"approved","approved_by","approved_at","decision_ref"}
REQUIRED_KINDS={"visual_identity":{"VISUAL_REFERENCE","DESIGN_TARGET"},"style_coherence":{"VISUAL_REFERENCE","STYLE_REVIEW"},"visual_storytelling":{"VISUAL_SCENE"},"character_environment_design":{"DESIGN_TARGET"},"color_and_composition":{"VISUAL_REFERENCE","STYLE_REVIEW"},"recognizability":{"VISUAL_REFERENCE","DESIGN_TARGET"},"animation_realizability":{"PRODUCTION_ESTIMATE"}}
TOP_FIELDS={"concept_variants_package","project_id","work_title","concept_id","visual_direction_id","format","facilitator_id","reviewer_id","team_member_ids","prepared_on","visual_direction","design_targets","visual_scenes","production_constraints","evidence_register","ratings","validation_checks","decision"}

def _text(v): return isinstance(v,str) and bool(v.strip())
def _sha(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()
def _f(c,p,m): return {"code":c,"path":p,"message":m}

def validate_visual_potential(data):
    errors=[];warnings=[]
    def add(c,p,m): errors.append(_f(c,p,m))
    if not isinstance(data,dict): return [_f("INPUT_TYPE","$","Input must be an object.")],warnings,None,None
    if set(data)!=TOP_FIELDS: add("INPUT_FIELDS","$","Input fields do not match the contract.")
    package=data.get("concept_variants_package");variant=None;cid=data.get("concept_id")
    if not isinstance(package,dict): add("UPSTREAM_PACKAGE","$.concept_variants_package","GEN-PROD-060 package required.")
    else:
        if set(package)!=PACKAGE_FIELDS: add("UPSTREAM_FIELDS","$.concept_variants_package","Complete GEN-PROD-060 package required.")
        if package.get("item_id")!="GEN-PROD-060": add("UPSTREAM_ID","$.concept_variants_package.item_id","Expected GEN-PROD-060.")
        if package.get("selection_status")!="NOT_SELECTED" or package.get("approval_status")!="NOT_APPROVED": add("UPSTREAM_STATE","$.concept_variants_package","Only unselected, unapproved concepts are assessed.")
        digest=package.get("variants_sha256")
        if not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest): add("HASH_FORMAT","$.concept_variants_package.variants_sha256","Lowercase SHA-256 required.")
        else:
            raw=dict(package);raw.pop("variants_sha256",None)
            if _sha(raw)!=digest: add("HASH_MISMATCH","$.concept_variants_package.variants_sha256","Upstream concept digest mismatch.")
        brief=package.get("variant_brief")
        if not isinstance(brief,dict) or set(brief)!=BRIEF_FIELDS or not all(_text(brief.get(k)) for k in BRIEF_FIELDS): add("UPSTREAM_BRIEF","$.concept_variants_package.variant_brief","Complete upstream brief required.")
        variants=package.get("variants")
        if not isinstance(variants,list): variants=[]
        matches=[v for v in variants if isinstance(v,dict) and v.get("variant_id")==cid]
        if len(matches)!=1: add("CONCEPT_LINK","$.concept_id","concept_id must identify exactly one upstream variant.")
        else: variant=matches[0]
    for k in ("project_id","work_title","concept_id","visual_direction_id","format","facilitator_id","reviewer_id","prepared_on"):
        if not _text(data.get(k)): add("REQUIRED","$."+k,k+" is required.")
    if isinstance(package,dict) and package.get("project_id")!=data.get("project_id"): add("PROJECT_LINK","$.project_id","Project ID must match upstream package.")
    if variant and data.get("work_title")!=variant.get("working_title"): add("TITLE_LINK","$.work_title","Work title must match linked concept.")
    team=data.get("team_member_ids")
    if not isinstance(team,list) or not team or not all(_text(x) for x in team): add("TEAM_REQUIRED","$.team_member_ids","Non-empty team list required.");team=[]
    if len(team)!=len(set(team)): add("TEAM_DUPLICATE","$.team_member_ids","Team member IDs must be unique.")
    if data.get("facilitator_id") not in team: add("FACILITATOR_TEAM","$.facilitator_id","Facilitator must belong to team.")
    if data.get("reviewer_id") not in team or data.get("reviewer_id")==data.get("facilitator_id"): add("REVIEWER_INDEPENDENCE","$.reviewer_id","Independent reviewer must be a different team member.")
    direction=data.get("visual_direction")
    if not isinstance(direction,dict) or set(direction)!=DIRECTION_FIELDS: add("DIRECTION_FIELDS","$.visual_direction","Visual direction must match the five-field contract.");direction={}
    for k in DIRECTION_FIELDS:
        if not _text(direction.get(k)): add("DIRECTION_REQUIRED","$.visual_direction."+k,k+" is required.")
    evidence=data.get("evidence_register");emap={}
    if not isinstance(evidence,list) or not evidence: add("EVIDENCE_REQUIRED","$.evidence_register","Evidence register must not be empty.");evidence=[]
    for i,e in enumerate(evidence):
        p="$.evidence_register["+str(i)+"]"
        if not isinstance(e,dict) or set(e)!=EVIDENCE_FIELDS: add("EVIDENCE_FIELDS",p,"Evidence record must match schema.");continue
        eid=e.get("evidence_id")
        if not _text(eid): add("EVIDENCE_ID",p+".evidence_id","Evidence ID required.");continue
        if eid in emap: add("EVIDENCE_DUPLICATE",p+".evidence_id","Evidence IDs must be unique.");continue
        emap[eid]=e
        if not isinstance(e.get("kind"),str) or e.get("kind") not in EVIDENCE_KINDS: add("EVIDENCE_KIND",p+".kind","Unknown evidence kind.")
        if not isinstance(e.get("status"),str) or e.get("status") not in EVIDENCE_STATUSES: add("EVIDENCE_STATUS",p+".status","Unknown evidence status.")
        for k in ("source","description"):
            if not _text(e.get(k)): add("EVIDENCE_TEXT",p+"."+k,k+" required.")
        if not isinstance(e.get("limitations"),list) or not e["limitations"] or not all(_text(x) for x in e["limitations"]): add("EVIDENCE_LIMITATIONS",p+".limitations","Evidence limitations required.")
    targets=data.get("design_targets")
    if not isinstance(targets,list) or not targets: add("TARGETS_REQUIRED","$.design_targets","At least one design target required.");targets=[]
    tids=[]
    for i,t in enumerate(targets):
        p="$.design_targets["+str(i)+"]"
        if not isinstance(t,dict) or set(t)!=TARGET_FIELDS: add("TARGET_FIELDS",p,"Design target must match schema.");continue
        for k in ("target_id","target_type","visual_description","design_evidence_ref"):
            if not _text(t.get(k)): add("TARGET_REQUIRED",p+"."+k,k+" is required.")
        if _text(t.get("target_id")): tids.append(t["target_id"])
        ref=t.get("design_evidence_ref");ev=emap.get(ref) if isinstance(ref,str) else None
        if not ev or ev.get("kind")!="DESIGN_TARGET": add("TARGET_EVIDENCE",p+".design_evidence_ref","Reference must resolve to DESIGN_TARGET evidence.")
    if len(tids)!=len(set(tids)): add("TARGET_DUPLICATE","$.design_targets","Target IDs must be unique.")
    scenes=data.get("visual_scenes")
    if not isinstance(scenes,list) or not scenes: add("SCENES_REQUIRED","$.visual_scenes","At least one visual scene required.");scenes=[]
    sids=[]
    for i,s in enumerate(scenes):
        p="$.visual_scenes["+str(i)+"]"
        if not isinstance(s,dict) or set(s)!=SCENE_FIELDS: add("SCENE_FIELDS",p,"Visual scene must match schema.");continue
        for k in ("scene_id","dramatic_purpose","visual_action","audience_read","visual_evidence_ref"):
            if not _text(s.get(k)): add("SCENE_REQUIRED",p+"."+k,k+" is required.")
        if _text(s.get("scene_id")): sids.append(s["scene_id"])
        ref=s.get("visual_evidence_ref");ev=emap.get(ref) if isinstance(ref,str) else None
        if not ev or ev.get("kind")!="VISUAL_SCENE": add("SCENE_EVIDENCE",p+".visual_evidence_ref","Reference must resolve to VISUAL_SCENE evidence.")
    if len(sids)!=len(set(sids)): add("SCENE_DUPLICATE","$.visual_scenes","Scene IDs must be unique.")
    constraints=data.get("production_constraints")
    if not isinstance(constraints,list) or not constraints or not all(_text(x) for x in constraints): add("CONSTRAINTS_REQUIRED","$.production_constraints","Production constraints must be explicit.")
    ratings=data.get("ratings")
    if not isinstance(ratings,dict) or set(ratings)!=set(CRITERIA): add("RATINGS_FIELDS","$.ratings","Exactly seven visual criteria required.");ratings={}
    scores={}
    for c in CRITERIA:
        r=ratings.get(c);p="$.ratings."+c
        if not isinstance(r,dict) or set(r)!=RATING_FIELDS: add("RATING_FIELDS",p,"Rating requires score, rationale, evidence_refs, confidence and limitations.");continue
        score=r.get("score")
        if not isinstance(score,int) or isinstance(score,bool) or not 1<=score<=5: add("SCORE_RANGE",p+".score","Score must be integer 1–5.")
        else: scores[c]=score
        if not _text(r.get("rationale")): add("RATIONALE_REQUIRED",p+".rationale","Rationale required.")
        if not isinstance(r.get("confidence"),str) or r.get("confidence") not in {"low","medium","high"}: add("CONFIDENCE_INVALID",p+".confidence","Confidence must be low, medium or high.")
        refs=r.get("evidence_refs")
        if not isinstance(refs,list) or not refs: add("RATING_EVIDENCE",p+".evidence_refs","Evidence references required.");refs=[]
        kinds=set()
        for ref in refs:
            if not isinstance(ref,str) or ref not in emap: add("EVIDENCE_DANGLING",p+".evidence_refs","Evidence reference does not resolve.")
            else: kinds.add(emap[ref]["kind"])
        if not REQUIRED_KINDS[c].issubset(kinds): add("EVIDENCE_KIND_REQUIRED",p+".evidence_refs","Criterion-specific evidence kinds are missing.")
        limits=r.get("limitations")
        if not isinstance(limits,list) or not limits or not all(_text(x) for x in limits): add("RATING_LIMITATIONS",p+".limitations","Rating limitations required.")
    checks=data.get("validation_checks")
    if not isinstance(checks,dict) or set(checks)!=set(CHECKS): add("CHECKS_FIELDS","$.validation_checks","All five readiness checks required.");checks={}
    for k in CHECKS:
        if not isinstance(checks.get(k),str) or checks.get(k) not in {"pass","revise","not_assessed"}: add("CHECK_VALUE","$.validation_checks."+k,"Check must be pass, revise or not_assessed.")
        elif checks[k]=="revise": warnings.append(k+" requires revision.")
        elif checks[k]=="not_assessed": warnings.append(k+" has not been assessed.")
    decision=data.get("decision")
    if not isinstance(decision,dict) or set(decision)!=DECISION_FIELDS: add("DECISION_FIELDS","$.decision","Decision must contain approved, approved_by, approved_at and decision_ref.");decision={}
    ready=not errors and len(scores)==len(CRITERIA) and all(checks.get(k)=="pass" for k in CHECKS)
    if not isinstance(decision.get("approved"),bool): add("DECISION_BOOLEAN","$.decision.approved","approved must be boolean.")
    approved=decision.get("approved") is True
    if approved and (not ready or decision.get("approved_by") not in team or decision.get("approved_by") in {data.get("facilitator_id"),data.get("reviewer_id")} or not _text(decision.get("approved_at")) or not _text(decision.get("decision_ref"))):
        add("APPROVAL_GATE","$.decision","Approval requires all checks, an independent team approver, timestamp and decision reference.");approved=False
    if not approved and any(_text(decision.get(k)) for k in ("approved_by","approved_at","decision_ref")): add("PREMATURE_APPROVAL","$.decision","Approval metadata cannot exist when approved is false.")
    average=round(sum(scores.values())/len(CRITERIA),2) if len(scores)==len(CRITERIA) else None
    if average is not None and average<3: warnings.append("visual potential score is below 3; revisit visual direction.")
    status="NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    return errors,warnings,status,average

def assess_visual_potential(data):
    errors,warnings,status,average=validate_visual_potential(data);d=data if isinstance(data,dict) else {}
    result={"item_id":ITEM_ID,"project_id":d.get("project_id"),"work_title":d.get("work_title"),"concept_id":d.get("concept_id"),
        "concept_variants_sha256":d.get("concept_variants_package",{}).get("variants_sha256") if isinstance(d.get("concept_variants_package"),dict) else None,
        "visual_direction_id":d.get("visual_direction_id"),"format":d.get("format"),"visual_direction":d.get("visual_direction",{}),
        "design_targets":d.get("design_targets",[]),"visual_scenes":d.get("visual_scenes",[]),"ratings":d.get("ratings",{}),
        "average_score":average,"production_constraints":d.get("production_constraints",[]),"evidence_register":d.get("evidence_register",[]),
        "validation_checks":d.get("validation_checks",{}),"facilitator_id":d.get("facilitator_id"),"independent_reviewer_id":d.get("reviewer_id"),
        "decision":d.get("decision",{}),"status":status,"errors":errors,"warnings":warnings,
        "selection_status":"NOT_SELECTED","approval_status":"APPROVED" if status=="APPROVED" else "NOT_APPROVED",
        "guardrails":["Visual scores are evaluator-supplied signals, not proof of originality or audience response.","The compiler does not inspect images, generate concept art, or certify animation feasibility.","APPROVED requires a separate independent human decision; no score or readiness check auto-approves.","Evidence status is recorded as supplied and is not independently verified."]}
    result["visual_potential_sha256"]=_sha(result)
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
    try:
        out=json.dumps(assess_visual_potential(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
        if a.output:a.output.write_text(out,encoding="utf-8")
        else:sys.stdout.write(out)
        return 0
    except (OSError,ValueError,json.JSONDecodeError) as e:
        print("GEN-PROD-064 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
