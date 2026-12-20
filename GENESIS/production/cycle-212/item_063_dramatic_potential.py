#!/usr/bin/env python3
"""GEN-PROD-063: evidence-linked assessment of dramatic potential for each concept."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path

CRITERIA=("conflict_definition","protagonist_agency","stakes_and_consequences","escalation_capacity","character_change","resolution_potential")
TOP_FIELDS={"concept_variants_package","evaluation_brief","evidence","assessments","evaluator","reviewer"}
PACKAGE_FIELDS={"item_id","project_id","upstream_synopsis_sha256","source_synopsis_title","variant_brief","variant_count","variants","comparison_dimensions","author","independent_reviewer","selection_status","approval_status","review_gates","guardrails","variants_sha256"}
VARIANT_FIELDS={"variant_id","working_title","core_premise","central_idea","theme_expression","protagonist","protagonist_goal","opposing_force","central_conflict","world_and_setting","distinctive_mechanism","emotional_promise","visual_promise","logline","story_direction","ending_direction","tradeoffs","departure_from_source"}
BRIEF_FIELDS={"format","target_audience","story_scope","constraints","evaluation_horizon"}
EVIDENCE_FIELDS={"evidence_id","kind","source","description","status","limitations"}
EVIDENCE_KINDS={"CONCEPT_MATERIAL","CONFLICT_ANALYSIS","STORY_STRUCTURE","CHARACTER_ANALYSIS","THEME_ANALYSIS","OTHER"}
EVIDENCE_STATUSES={"OBSERVED","INFERRED","ASSUMED","UNKNOWN","SYNTHETIC"}
RATING_FIELDS={"score","rationale","evidence_refs","confidence","limitations"}
ASSESSMENT_FIELDS={"variant_id","dramatic_engine","criteria","failure_modes","revision_levers","open_questions"}
CONFIDENCE={"low","medium","high"}
REQUIRED_KINDS={
"conflict_definition":{"CONFLICT_ANALYSIS","CONCEPT_MATERIAL"},
"protagonist_agency":{"CHARACTER_ANALYSIS","CONCEPT_MATERIAL"},
"stakes_and_consequences":{"CONFLICT_ANALYSIS","STORY_STRUCTURE"},
"escalation_capacity":{"STORY_STRUCTURE","CONFLICT_ANALYSIS"},
"character_change":{"CHARACTER_ANALYSIS","THEME_ANALYSIS"},
"resolution_potential":{"STORY_STRUCTURE","THEME_ANALYSIS"}}

def _text(v): return isinstance(v,str) and bool(v.strip())
def _sha(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()

def validate_dramatic_potential(data):
    findings=[]
    def add(code,path,message): findings.append({"code":code,"path":path,"message":message})
    if not isinstance(data,dict): return [{"code":"INPUT_TYPE","path":"$","message":"Input must be an object."}]
    if set(data)!=TOP_FIELDS: add("INPUT_FIELDS","$","Input must contain exactly the declared six fields.")
    package=data.get("concept_variants_package"); variants=[]
    if not isinstance(package,dict): add("UPSTREAM_PACKAGE","$.concept_variants_package","GEN-PROD-060 package is required.")
    else:
        if set(package)!=PACKAGE_FIELDS: add("UPSTREAM_FIELDS","$.concept_variants_package","Expected the complete GEN-PROD-060 output contract.")
        if package.get("item_id")!="GEN-PROD-060": add("UPSTREAM_ID","$.concept_variants_package.item_id","Expected GEN-PROD-060.")
        if not _text(package.get("project_id")): add("PROJECT_REQUIRED","$.concept_variants_package.project_id","Project ID required.")
        if not _text(package.get("project_id")): add("PROJECT_REQUIRED","$.concept_variants_package.project_id","Project ID is required.")
        if package.get("selection_status")!="NOT_SELECTED" or package.get("approval_status")!="NOT_APPROVED":
            add("UPSTREAM_STATE","$.concept_variants_package","Concept alternatives must remain unselected and unapproved.")
        digest=package.get("variants_sha256")
        if not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest): add("HASH_FORMAT","$.concept_variants_package.variants_sha256","Lowercase SHA-256 digest required.")
        else:
            unhashed=dict(package);unhashed.pop("variants_sha256",None)
            if _sha(unhashed)!=digest: add("HASH_MISMATCH","$.concept_variants_package.variants_sha256","Upstream concept package digest mismatch.")
        brief=package.get("variant_brief")
        if not isinstance(brief,dict) or set(brief)!={"creative_goal","non_negotiable_elements","permitted_change_space","target_audience","format","constraints","variant_count_rationale"} or not all(_text(brief.get(k)) for k in ("creative_goal","non_negotiable_elements","permitted_change_space","target_audience","format","constraints","variant_count_rationale")):
            add("UPSTREAM_BRIEF","$.concept_variants_package.variant_brief","Complete GEN-PROD-060 brief required.")
        variants=package.get("variants")
        if not isinstance(variants,list) or len(variants)<3: add("VARIANTS_REQUIRED","$.concept_variants_package.variants","At least three variants required.");variants=[]
        if package.get("variant_count")!=len(variants): add("VARIANT_COUNT","$.concept_variants_package.variant_count","variant_count must match variants.")
        ids=[]
        for i,v in enumerate(variants):
            path="$.concept_variants_package.variants["+str(i)+"]"
            if not isinstance(v,dict) or set(v)!=VARIANT_FIELDS: add("VARIANT_FIELDS",path,"Complete GEN-PROD-060 variant contract required.");continue
            if not _text(v.get("variant_id")): add("VARIANT_ID",path+".variant_id","Variant ID required.")
            else: ids.append(v["variant_id"])
            for field in VARIANT_FIELDS-{"variant_id"}:
                if not _text(v.get(field)): add("VARIANT_TEXT",path+"."+field,"Concept field must be non-empty.")
        if len(ids)!=len(set(ids)): add("VARIANT_DUPLICATE","$.concept_variants_package.variants","Variant IDs must be unique.")
    brief=data.get("evaluation_brief")
    if not isinstance(brief,dict) or set(brief)!=BRIEF_FIELDS:
        add("BRIEF_FIELDS","$.evaluation_brief","Evaluation brief must contain format, target_audience, story_scope, constraints, evaluation_horizon.");brief={}
    for k in BRIEF_FIELDS:
        if not _text(brief.get(k)): add("BRIEF_REQUIRED","$.evaluation_brief."+k,"Field is required.")
    evidence=data.get("evidence");emap={}
    if not isinstance(evidence,list) or not evidence: add("EVIDENCE_REQUIRED","$.evidence","Evidence register must not be empty.");evidence=[]
    for i,e in enumerate(evidence):
        path="$.evidence["+str(i)+"]"
        if not isinstance(e,dict) or set(e)!=EVIDENCE_FIELDS: add("EVIDENCE_FIELDS",path,"Evidence record must match declared schema.");continue
        eid=e.get("evidence_id")
        if not _text(eid): add("EVIDENCE_ID",path+".evidence_id","Evidence ID required.");continue
        if eid in emap: add("EVIDENCE_DUPLICATE",path+".evidence_id","Evidence IDs must be unique.");continue
        emap[eid]=e
        if not isinstance(e.get("kind"),str) or e.get("kind") not in EVIDENCE_KINDS: add("EVIDENCE_KIND",path+".kind","Unknown evidence kind.")
        if not isinstance(e.get("status"),str) or e.get("status") not in EVIDENCE_STATUSES: add("EVIDENCE_STATUS",path+".status","Unknown evidence status.")
        for k in ("source","description"):
            if not _text(e.get(k)): add("EVIDENCE_TEXT",path+"."+k,k+" is required.")
        if not isinstance(e.get("limitations"),list) or not e["limitations"] or not all(_text(x) for x in e["limitations"]):
            add("EVIDENCE_LIMITATIONS",path+".limitations","Evidence limitations required.")
    assessments=data.get("assessments")
    variant_ids={v.get("variant_id") for v in variants if isinstance(v,dict) and _text(v.get("variant_id"))}
    if not isinstance(assessments,list) or len(assessments)!=len(variant_ids):
        add("ASSESSMENT_COVERAGE","$.assessments","Exactly one assessment per concept variant required.");assessments=assessments if isinstance(assessments,list) else []
    seen=[]
    for i,a in enumerate(assessments):
        path="$.assessments["+str(i)+"]"
        if not isinstance(a,dict) or set(a)!=ASSESSMENT_FIELDS: add("ASSESSMENT_FIELDS",path,"Assessment must match declared schema.");continue
        vid=a.get("variant_id")
        if not isinstance(vid,str) or vid not in variant_ids: add("ASSESSMENT_VARIANT",path+".variant_id","Unknown concept variant.")
        seen.append(vid)
        if not _text(a.get("dramatic_engine")): add("ENGINE_REQUIRED",path+".dramatic_engine","Explain how the conflict renews and escalates.")
        for field in ("failure_modes","revision_levers","open_questions"):
            values=a.get(field)
            if not isinstance(values,list) or not values or not all(_text(x) for x in values): add("ASSESSMENT_NOTES",path+"."+field,field+" must contain explicit items.")
        criteria=a.get("criteria")
        if not isinstance(criteria,dict) or set(criteria)!=set(CRITERIA): add("CRITERIA_FIELDS",path+".criteria","All six dramatic dimensions required.");criteria={}
        for criterion in CRITERIA:
            r=criteria.get(criterion);rpath=path+".criteria."+criterion
            if not isinstance(r,dict) or set(r)!=RATING_FIELDS: add("RATING_FIELDS",rpath,"Rating requires score, rationale, evidence_refs, confidence, limitations.");continue
            score=r.get("score")
            if not isinstance(score,int) or isinstance(score,bool) or not 0<=score<=5: add("SCORE_RANGE",rpath+".score","Score must be integer 0–5.")
            if not _text(r.get("rationale")): add("RATIONALE_REQUIRED",rpath+".rationale","Rationale required.")
            if not isinstance(r.get("confidence"),str) or r.get("confidence") not in CONFIDENCE: add("CONFIDENCE_INVALID",rpath+".confidence","Confidence must be low, medium or high.")
            refs=r.get("evidence_refs")
            if not isinstance(refs,list) or not refs: add("RATING_EVIDENCE",rpath+".evidence_refs","Evidence references required.");refs=[]
            resolved=[]
            for j,ref in enumerate(refs):
                if not isinstance(ref,str) or ref not in emap: add("EVIDENCE_DANGLING",rpath+".evidence_refs["+str(j)+"]","Evidence reference does not resolve.")
                else: resolved.append(emap[ref])
            kinds={x.get("kind") for x in resolved}
            if not REQUIRED_KINDS[criterion].issubset(kinds): add("EVIDENCE_KIND_REQUIRED",rpath+".evidence_refs","Required evidence kinds: "+", ".join(sorted(REQUIRED_KINDS[criterion]))+".")
            limits=r.get("limitations")
            if not isinstance(limits,list) or not limits or not all(_text(x) for x in limits): add("RATING_LIMITATIONS",rpath+".limitations","Limitations required.")
    if len(seen)!=len(set(seen)): add("ASSESSMENT_DUPLICATE","$.assessments","Each variant may be assessed once.")
    if set(seen)!=variant_ids: add("ASSESSMENT_SET","$.assessments","Assessment IDs must exactly match variants.")
    if not _text(data.get("evaluator")) or not _text(data.get("reviewer")): add("REVIEWERS_REQUIRED","$","Evaluator and reviewer required.")
    elif data["evaluator"].strip()==data["reviewer"].strip(): add("REVIEWER_INDEPENDENCE","$.reviewer","Evaluator and reviewer must differ.")
    return findings

def compile_dramatic_potential(data):
    findings=validate_dramatic_potential(data)
    if findings: raise ValueError(json.dumps(findings,ensure_ascii=False,sort_keys=True))
    rows=[]
    for a in sorted(data["assessments"],key=lambda x:x["variant_id"]):
        dims={};total=0
        for c in CRITERIA:
            r=a["criteria"][c];total+=r["score"]
            dims[c]={"score_0_to_5":r["score"],"rationale":r["rationale"],"evidence_refs":list(r["evidence_refs"]),"confidence":r["confidence"],"limitations":list(r["limitations"])}
        rows.append({"variant_id":a["variant_id"],"dramatic_engine":a["dramatic_engine"],"dimensions":dims,
            "dramatic_potential_index_0_to_100":round(total/(len(CRITERIA)*5)*100,2),
            "failure_modes":list(a["failure_modes"]),"revision_levers":list(a["revision_levers"]),"open_questions":list(a["open_questions"])})
    result={"item_id":"GEN-PROD-063","source_title":"Проверка драматургического потенциала.","upstream_item_id":"GEN-PROD-060",
        "project_id":data["concept_variants_package"]["project_id"],"concept_variants_sha256":data["concept_variants_package"]["variants_sha256"],
        "evaluation_brief":data["evaluation_brief"],"assessment_rows":rows,
        "evidence_register":[{"evidence_id":e["evidence_id"],"kind":e["kind"],"source":e["source"],"status":e["status"],"limitations":list(e["limitations"])} for e in sorted(data["evidence"],key=lambda x:x["evidence_id"])],
        "evaluator":data["evaluator"],"independent_reviewer":data["reviewer"],"review_status":"DRAFT_FOR_DRAMATURG_REVIEW",
        "selection_status":"NOT_SELECTED","approval_status":"NOT_APPROVED","decision_support_only":True,
        "guardrails":["Index summarizes evaluator-supplied judgments; it is not proof of dramatic quality or audience response.","The compiler does not generate story beats, prove causality, or certify the ending.","A high index cannot replace human dramaturgical review; a low index is a revision signal, not automatic rejection.","No ranking, winner, selection or approval is produced."],
        "human_review_questions":["Can the protagonist's actions materially change the situation?","Does opposition actively resist the protagonist rather than merely delay them?","Do stakes and consequences escalate through choices?","Can the dramatic engine sustain the intended format and duration?","Does the ending resolve the central dramatic question without erasing the conflict's cost?"]}
    result["dramatic_potential_sha256"]=_sha(result)
    return result

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("input",type=Path);parser.add_argument("-o","--output",type=Path);args=parser.parse_args(argv)
    try:
        out=json.dumps(compile_dramatic_potential(json.loads(args.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
        if args.output:args.output.write_text(out,encoding="utf-8")
        else:sys.stdout.write(out)
        return 0
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        print("GEN-PROD-063 ERROR:",exc,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
