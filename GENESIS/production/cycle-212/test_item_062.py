"""Contract tests for GEN-PROD-062 audience-fit compiler."""
import copy
import unittest
from item_062_audience_fit import CRITERIA, _sha, compile_audience_fit, validate_audience_fit

def variant(i, premise):
    return {"variant_id":f"V{i}","working_title":f"Concept {i}","core_premise":premise,
    "central_idea":f"Central idea {i}","theme_expression":f"Theme {i}","protagonist":f"Hero {i}",
    "protagonist_goal":f"Goal {i}","opposing_force":f"Opposition {i}","central_conflict":f"Conflict {i}",
    "world_and_setting":f"World {i}","distinctive_mechanism":f"Mechanism {i}","emotional_promise":f"Emotion {i}",
    "visual_promise":f"Visual {i}","logline":f"Logline {i}","story_direction":f"Direction {i}",
    "ending_direction":f"Ending {i}","tradeoffs":f"Tradeoffs {i}","departure_from_source":f"Departure {i}"}

def package():
    p={"item_id":"GEN-PROD-060","project_id":"TEST-PROJECT","upstream_synopsis_sha256":"a"*64,
    "source_synopsis_title":"The Last Gate","variant_brief":{"creative_goal":"Compare three flood-story concepts.",
    "non_negotiable_elements":"A river crisis and collective choice.","permitted_change_space":"Hero, genre and dramatic engine.",
    "target_audience":"Family audience.","format":"Animated special.","constraints":"No unsupported claims.",
    "variant_count_rationale":"Three distinct dramatic engines."},
    "variant_count":3,"variants":[variant(1,"A novice engineer unites rival families to open a floodgate."),
    variant(2,"A radio host restores a silenced flood warning network."),
    variant(3,"Two siblings evacuate a floating market before a river changes course.")],
    "comparison_dimensions":["central idea","theme expression","protagonist and goal","central conflict","world and setting",
    "distinctive mechanism","emotional promise","visual promise","story direction and ending","tradeoffs and departure from source"],
    "author":"WP01","independent_reviewer":"QA","selection_status":"NOT_SELECTED","approval_status":"NOT_APPROVED",
    "review_gates":["Human selection required."],"guardrails":["No automatic selection."]}
    p["variants_sha256"]=_sha(p)
    return p

def profile(name):
    return {"name":name,"needs":["shared experience"],"interests":["adventure and discovery"],
    "viewing_context":["family co-viewing"],"accessibility_needs":["clear dialogue and captions"],
    "prior_knowledge":["no specialist knowledge assumed"]}

def audience_decision():
    return {"item_id":"GEN-PROD-003","algorithm_version":"1.0.0","status":"READY_FOR_APPROVAL",
    "primary_audience":profile("Family co-viewers"),"secondary_audiences":[profile("Animation enthusiasts")],
    "excluded_audiences":[],"audience_rationale":"The work is intended to support shared family viewing.",
    "confidence":1.0,"reasons":["Primary segment explicitly supplied."],"warnings":[],"required_followups":[],
    "requires_human_approval":True,"decision":None}

def evidence_records():
    out=[]
    for skey,name in (("PRIMARY","Family co-viewers"),("SECONDARY-001","Animation enthusiasts")):
        out.append({"evidence_id":f"AUD-{skey}","kind":"AUDIENCE_PROFILE","source":f"fixture://audience/{skey}",
        "description":f"Synthetic audience profile for {name}.","status":"SYNTHETIC",
        "limitations":["Synthetic fixture; not actual audience research."]})
    for i in range(1,4):
        for prefix,kind in (("CON","CONCEPT_MATERIAL"),("ACC","ACCESSIBILITY_REVIEW"),("REP","REPRESENTATION_REVIEW")):
            out.append({"evidence_id":f"{prefix}-V{i}","kind":kind,"source":f"fixture://{prefix.lower()}/v{i}",
            "description":f"Synthetic {kind} record for V{i}.","status":"SYNTHETIC",
            "limitations":["Synthetic fixture; no real review or audience test."]})
    return out

def assessment(i, skey, sname):
    criteria={}
    for c in CRITERIA:
        prefix="ACC" if c=="accessibility_fit" else "REP" if c=="representation_and_inclusion" else "CON"
        criteria[c]={"score":3,"rationale":f"Provisional {c} assessment for V{i} and {sname}.",
        "evidence_refs":[f"AUD-{skey}",f"{prefix}-V{i}"],"confidence":"low",
        "limitations":["Synthetic evidence; human review and real research remain required."]}
    return {"variant_id":f"V{i}","segment_key":skey,"segment_name":sname,"criteria":criteria,
    "risks":[f"Risk for V{i}/{skey}"],"recommendations":[f"Recommendation for V{i}/{skey}"],
    "adaptations":[f"Adaptation to test for V{i}/{skey}"],"unresolved_questions":[f"Open question for V{i}/{skey}"]}

def sample():
    return {"concept_variants_package":package(),"audience_decision":audience_decision(),
    "evidence":evidence_records(),"assessments":[assessment(i,k,n) for i in range(1,4)
    for k,n in (("PRIMARY","Family co-viewers"),("SECONDARY-001","Animation enthusiasts"))],
    "evaluator":"Writer A","reviewer":"Editor B"}

class AudienceFit062Tests(unittest.TestCase):
    def codes(self,d): return {x["code"] for x in validate_audience_fit(d)}
    def test_valid(self): self.assertEqual(compile_audience_fit(sample())["item_id"],"GEN-PROD-062")
    def test_deterministic_hash(self): self.assertEqual(compile_audience_fit(sample())["audience_fit_sha256"],compile_audience_fit(sample())["audience_fit_sha256"])
    def test_upstream_hash_bound(self): self.assertEqual(compile_audience_fit(sample())["concept_variants_sha256"],sample()["concept_variants_package"]["variants_sha256"])
    def test_hash_tamper(self):
        d=sample();d["concept_variants_package"]["variants"][0]["working_title"]="changed"
        self.assertIn("UPSTREAM_HASH_MISMATCH",self.codes(d))
    def test_wrong_package_id(self):
        d=sample();d["concept_variants_package"]["item_id"]="GEN-PROD-059"
        self.assertIn("UPSTREAM_ID",self.codes(d))
    def test_selected_package_rejected(self):
        d=sample();d["concept_variants_package"]["selection_status"]="SELECTED"
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_STATE",self.codes(d))
    def test_missing_project_id(self):
        d=sample();d["concept_variants_package"]["project_id"]=""
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_PROJECT",self.codes(d))
    def test_missing_variant_field(self):
        d=sample();del d["concept_variants_package"]["variants"][0]["logline"]
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANT_FIELDS",self.codes(d))
    def test_two_variants_rejected(self):
        d=sample();d["concept_variants_package"]["variants"]=d["concept_variants_package"]["variants"][:2]
        d["concept_variants_package"]["variant_count"]=2
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANTS_REQUIRED",self.codes(d))
    def test_duplicate_variant_id(self):
        d=sample();d["concept_variants_package"]["variants"][1]["variant_id"]="V1"
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANT_ID_DUPLICATE",self.codes(d))
    def test_wrong_audience_item(self):
        d=sample();d["audience_decision"]["item_id"]="GEN-PROD-004"
        self.assertIn("AUDIENCE_DECISION_ID",self.codes(d))
    def test_unready_audience_blocks(self):
        d=sample();d["audience_decision"]["status"]="NEEDS_INPUT"
        self.assertIn("AUDIENCE_DECISION_STATE",self.codes(d))
    def test_missing_primary_segment(self):
        d=sample();d["audience_decision"]["primary_audience"]=None
        self.assertIn("PRIMARY_AUDIENCE",self.codes(d))
    def test_missing_profile_dimension(self):
        d=sample();del d["audience_decision"]["primary_audience"]["needs"]
        self.assertIn("PROFILE_DIMENSION",self.codes(d))
    def test_empty_profile_dimension(self):
        d=sample();d["audience_decision"]["primary_audience"]["interests"]=[]
        self.assertIn("PROFILE_DIMENSION",self.codes(d))
    def test_duplicate_segment_names(self):
        d=sample();d["audience_decision"]["secondary_audiences"][0]["name"]="Family co-viewers"
        self.assertIn("PROFILE_NAME_DUPLICATE",self.codes(d))
    def test_audience_rationale_required(self):
        d=sample();d["audience_decision"]["audience_rationale"]=""
        self.assertIn("AUDIENCE_RATIONALE",self.codes(d))
    def test_audience_confidence_range(self):
        d=sample();d["audience_decision"]["confidence"]=1.5
        self.assertIn("AUDIENCE_CONFIDENCE",self.codes(d))
    def test_followups_block_assessment(self):
        d=sample();d["audience_decision"]["required_followups"]=["Set primary audience"]
        self.assertIn("AUDIENCE_FOLLOWUPS",self.codes(d))
    def test_profile_warnings_block_assessment(self):
        d=sample();d["audience_decision"]["warnings"]=["Accessibility needs unresolved"]
        self.assertIn("AUDIENCE_WARNINGS",self.codes(d))
    def test_locked_requires_approval_proof(self):
        d=sample();d["audience_decision"]["status"]="LOCKED"
        self.assertIn("AUDIENCE_LOCK_PROOF",self.codes(d))
    def test_ready_profile_cannot_carry_approval(self):
        d=sample();d["audience_decision"]["decision"]={"status":"APPROVED","approved_by":"X","approved_at":"now"}
        self.assertIn("AUDIENCE_PREMATURE_APPROVAL",self.codes(d))
    def test_locked_profile_with_approval_is_provisional_review(self):
        d=sample();d["audience_decision"]["status"]="LOCKED"
        d["audience_decision"]["decision"]={"status":"APPROVED","approved_by":"Producer","approved_at":"2026-12-20"}
        self.assertEqual(compile_audience_fit(d)["assessment_status"],"DRAFT_FOR_INDEPENDENT_REVIEW")
    def test_missing_assessment_pair(self):
        d=sample();d["assessments"].pop()
        self.assertIn("ASSESSMENT_COVERAGE",self.codes(d))
    def test_unknown_variant(self):
        d=sample();d["assessments"][0]["variant_id"]="V99"
        self.assertIn("ASSESSMENT_VARIANT",self.codes(d))
    def test_unknown_segment(self):
        d=sample();d["assessments"][0]["segment_key"]="SECONDARY-009"
        self.assertIn("ASSESSMENT_SEGMENT",self.codes(d))
    def test_segment_name_must_match(self):
        d=sample();d["assessments"][0]["segment_name"]="Different segment"
        self.assertIn("ASSESSMENT_SEGMENT_NAME",self.codes(d))
    def test_duplicate_pair(self):
        d=sample();d["assessments"][1]["segment_key"]="PRIMARY";d["assessments"][1]["segment_name"]="Family co-viewers"
        self.assertIn("ASSESSMENT_DUPLICATE",self.codes(d))
    def test_missing_criterion(self):
        d=sample();del d["assessments"][0]["criteria"]["accessibility_fit"]
        self.assertIn("CRITERIA_FIELDS",self.codes(d))
    def test_score_range(self):
        d=sample();d["assessments"][0]["criteria"]["needs_alignment"]["score"]=6
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_boolean_score(self):
        d=sample();d["assessments"][0]["criteria"]["needs_alignment"]["score"]=True
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_evidence_required(self):
        d=sample();d["assessments"][0]["criteria"]["needs_alignment"]["evidence_refs"]=[]
        self.assertIn("RATING_EVIDENCE",self.codes(d))
    def test_dangling_evidence(self):
        d=sample();d["assessments"][0]["criteria"]["needs_alignment"]["evidence_refs"]=["NOPE"]
        self.assertIn("EVIDENCE_DANGLING",self.codes(d))
    def test_criterion_requires_specific_evidence(self):
        d=sample();d["assessments"][0]["criteria"]["accessibility_fit"]["evidence_refs"]=["AUD-PRIMARY","CON-V1"]
        self.assertIn("EVIDENCE_KIND_REQUIRED",self.codes(d))
    def test_duplicate_evidence_id(self):
        d=sample();d["evidence"][1]["evidence_id"]=d["evidence"][0]["evidence_id"]
        self.assertIn("EVIDENCE_DUPLICATE",self.codes(d))
    def test_invalid_evidence_status(self):
        d=sample();d["evidence"][0]["status"]="VERIFIED"
        self.assertIn("EVIDENCE_STATUS",self.codes(d))
    def test_rating_limitations_required(self):
        d=sample();d["assessments"][0]["criteria"]["needs_alignment"]["limitations"]=[]
        self.assertIn("RATING_LIMITATIONS",self.codes(d))
    def test_assessment_notes_required(self):
        d=sample();d["assessments"][0]["adaptations"]=[]
        self.assertIn("ASSESSMENT_NOTES",self.codes(d))
    def test_evaluator_and_reviewer_must_differ(self):
        d=sample();d["reviewer"]=d["evaluator"]
        self.assertIn("REVIEWER_INDEPENDENCE",self.codes(d))
    def test_no_automatic_selection(self):
        out=compile_audience_fit(sample())
        self.assertEqual(out["selection_status"],"NOT_SELECTED")
        self.assertNotIn("ranking",out)
    def test_no_automatic_approval(self): self.assertEqual(compile_audience_fit(sample())["approval_status"],"NOT_APPROVED")
    def test_age_is_separate(self): self.assertNotIn("age_suitability",CRITERIA)
    def test_matrix_covers_every_pair(self): self.assertEqual(len(compile_audience_fit(sample())["assessment_rows"]),6)
    def test_score_arithmetic(self): self.assertEqual(compile_audience_fit(sample())["assessment_rows"][0]["fit_index_0_to_100"],60.0)
    def test_rows_sorted(self):
        d=sample();d["assessments"].reverse()
        rows=compile_audience_fit(d)["assessment_rows"]
        self.assertEqual([(x["variant_id"],x["segment_key"]) for x in rows],sorted((x["variant_id"],x["segment_key"]) for x in rows))
    def test_input_is_not_mutated(self):
        d=sample();before=copy.deepcopy(d);compile_audience_fit(d)
        self.assertEqual(d,before)

    def test_non_string_audience_status(self):
        d=sample();d["audience_decision"]["status"]=["LOCKED"]
        self.assertIn("AUDIENCE_DECISION_STATE",self.codes(d))
    def test_non_string_evidence_kind(self):
        d=sample();d["evidence"][0]["kind"]=["AUDIENCE_PROFILE"]
        self.assertIn("EVIDENCE_KIND",self.codes(d))
    def test_non_string_evidence_status(self):
        d=sample();d["evidence"][0]["status"]=["SYNTHETIC"]
        self.assertIn("EVIDENCE_STATUS",self.codes(d))
    def test_non_string_variant_id(self):
        d=sample();d["assessments"][0]["variant_id"]=["V1"]
        self.assertIn("ASSESSMENT_VARIANT",self.codes(d))
    def test_non_string_segment_key(self):
        d=sample();d["assessments"][0]["segment_key"]=["PRIMARY"]
        self.assertIn("ASSESSMENT_SEGMENT",self.codes(d))
    def test_non_string_rating_confidence(self):
        d=sample();d["assessments"][0]["criteria"]["needs_alignment"]["confidence"]=["low"]
        self.assertIn("CONFIDENCE_INVALID",self.codes(d))
    def test_non_object_package_fails_closed(self):
        d=sample();d["concept_variants_package"]="not-an-object"
        self.assertIn("UPSTREAM_PACKAGE",self.codes(d))

if __name__ == "__main__": unittest.main()
