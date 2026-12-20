"""Contract tests for GEN-PROD-061."""
import copy
import unittest
from item_061_concept_evaluation import CRITERIA, _canonical_sha, compile_concept_evaluation, validate_concept_evaluation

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
    "comparison_dimensions":["idea","theme","hero","conflict"],"author":"WP01","independent_reviewer":"QA",
    "selection_status":"NOT_SELECTED","approval_status":"NOT_APPROVED","review_gates":["Human selection required."],
    "guardrails":["No automatic selection."]}
    p["variants_sha256"]=_canonical_sha(p)
    return p

def evidence_records():
    out=[]
    for i in range(1,4):
        for prefix,kind in (("CMP","COMPARATOR"),("CRE","CREATIVE_MATERIAL"),("PROD","PRODUCTION_CONTEXT"),("AUD","AUDIENCE_CONTEXT")):
            out.append({"evidence_id":f"{prefix}-V{i}","kind":kind,"source":f"fixture://{prefix.lower()}/v{i}",
            "description":f"Synthetic {kind} record for V{i}.","status":"SYNTHETIC",
            "limitations":["Synthetic fixture only; not real-world verification."]})
    return out

def assessment(i):
    refs={"originality":[f"CMP-V{i}"],"expressiveness":[f"CRE-V{i}"],
    "feasibility":[f"PROD-V{i}"],"potential":[f"AUD-V{i}"]}
    criteria={}
    for c in CRITERIA:
        criteria[c]={"score":3,"rationale":f"Provisional {c} assessment for V{i}.",
        "evidence_refs":refs[c],"confidence":"low","limitations":["Evidence is synthetic and incomplete."]}
    return {"variant_id":f"V{i}","criteria":criteria,"strengths":[f"Strength V{i}"],
    "weaknesses":[f"Weakness V{i}"],"risks":[f"Risk V{i}"],"unresolved_questions":[f"Question V{i}"],
    "tradeoffs":[f"Tradeoff V{i}"]}

def sample():
    return {"concept_variants_package":package(),"evaluation_brief":{
    "target_audience":"Family audience; final band unknown.","format":"Animated special.",
    "production_constraints":"No approved budget or schedule.","resource_envelope":"Crew and tools unknown.",
    "evaluation_horizon":"Concept-stage only.","weights":{c:25 for c in CRITERIA}},
    "evidence":evidence_records(),"assessments":[assessment(1),assessment(2),assessment(3)],
    "evaluator":"Writer A","reviewer":"Editor B"}

class ConceptEvaluationTests(unittest.TestCase):
    def codes(self,d): return {x["code"] for x in validate_concept_evaluation(d)}
    def test_valid(self): self.assertEqual(compile_concept_evaluation(sample())["item_id"],"GEN-PROD-061")
    def test_deterministic_hash(self): self.assertEqual(compile_concept_evaluation(sample())["evaluation_sha256"],compile_concept_evaluation(sample())["evaluation_sha256"])
    def test_upstream_hash_bound(self): self.assertEqual(compile_concept_evaluation(sample())["upstream_variants_sha256"],sample()["concept_variants_package"]["variants_sha256"])
    def test_hash_tamper_rejected(self):
        d=sample(); d["concept_variants_package"]["variants"][0]["working_title"]="Tampered"
        self.assertIn("UPSTREAM_HASH_MISMATCH",self.codes(d))
    def test_wrong_upstream_id(self):
        d=sample(); d["concept_variants_package"]["item_id"]="GEN-PROD-059"
        self.assertIn("UPSTREAM_ID",self.codes(d))
    def test_selected_package_rejected(self):
        d=sample(); d["concept_variants_package"]["selection_status"]="SELECTED"; d["concept_variants_package"]["variants_sha256"]=_canonical_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_STATE",self.codes(d))
    def test_approved_package_rejected(self):
        d=sample(); d["concept_variants_package"]["approval_status"]="APPROVED"; d["concept_variants_package"]["variants_sha256"]=_canonical_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_STATE",self.codes(d))
    def test_two_variants_rejected(self):
        d=sample(); d["concept_variants_package"]["variants"]=d["concept_variants_package"]["variants"][:2]; d["concept_variants_package"]["variant_count"]=2
        d["concept_variants_package"]["variants_sha256"]=_canonical_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANTS_REQUIRED",self.codes(d))
    def test_duplicate_variant_id(self):
        d=sample(); d["concept_variants_package"]["variants"][1]["variant_id"]="V1"
        d["concept_variants_package"]["variants_sha256"]=_canonical_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANT_ID_DUPLICATE",self.codes(d))
    def test_missing_variant_field(self):
        d=sample(); del d["concept_variants_package"]["variants"][0]["logline"]
        d["concept_variants_package"]["variants_sha256"]=_canonical_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANT_FIELDS",self.codes(d))

    def test_upstream_package_missing_field(self):
        d=sample(); del d["concept_variants_package"]["guardrails"]
        d["concept_variants_package"]["variants_sha256"]=_canonical_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_FIELDS",self.codes(d))
    def test_upstream_brief_missing_field(self):
        d=sample(); del d["concept_variants_package"]["variant_brief"]["target_audience"]
        d["concept_variants_package"]["variants_sha256"]=_canonical_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_BRIEF",self.codes(d))
    def test_upstream_author_reviewer_must_differ(self):
        d=sample(); d["concept_variants_package"]["independent_reviewer"]=d["concept_variants_package"]["author"]
        d["concept_variants_package"]["variants_sha256"]=_canonical_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_REVIEWER",self.codes(d))

    def test_missing_assessment(self):
        d=sample(); d["assessments"].pop()
        self.assertIn("ASSESSMENT_COVERAGE",self.codes(d))
    def test_unknown_assessment_variant(self):
        d=sample(); d["assessments"][0]["variant_id"]="V99"
        self.assertIn("ASSESSMENT_VARIANT",self.codes(d))
    def test_duplicate_assessment(self):
        d=sample(); d["assessments"][1]["variant_id"]="V1"
        self.assertIn("ASSESSMENT_DUPLICATE",self.codes(d))
    def test_missing_criterion(self):
        d=sample(); del d["assessments"][0]["criteria"]["potential"]
        self.assertIn("CRITERIA_FIELDS",self.codes(d))
    def test_extra_criterion(self):
        d=sample(); d["assessments"][0]["criteria"]["market"]=d["assessments"][0]["criteria"]["potential"]
        self.assertIn("CRITERIA_FIELDS",self.codes(d))
    def test_score_below_zero(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["score"]=-1
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_score_above_five(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["score"]=6
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_boolean_score_rejected(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["score"]=True
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_missing_rationale(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["rationale"]=""
        self.assertIn("RATIONALE_REQUIRED",self.codes(d))
    def test_invalid_confidence(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["confidence"]="certain"
        self.assertIn("CONFIDENCE_INVALID",self.codes(d))
    def test_missing_evidence_ref(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["evidence_refs"]=[]
        self.assertIn("RATING_EVIDENCE_REQUIRED",self.codes(d))
    def test_dangling_evidence_ref(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["evidence_refs"]=["NOPE"]
        self.assertIn("EVIDENCE_DANGLING",self.codes(d))
    def test_originality_requires_comparator(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["evidence_refs"]=["CRE-V1"]
        self.assertIn("CRITERION_EVIDENCE_KIND",self.codes(d))
    def test_expressiveness_requires_creative_material(self):
        d=sample(); d["assessments"][0]["criteria"]["expressiveness"]["evidence_refs"]=["CMP-V1"]
        self.assertIn("CRITERION_EVIDENCE_KIND",self.codes(d))
    def test_feasibility_requires_production_context(self):
        d=sample(); d["assessments"][0]["criteria"]["feasibility"]["evidence_refs"]=["CRE-V1"]
        self.assertIn("CRITERION_EVIDENCE_KIND",self.codes(d))
    def test_potential_requires_audience_context(self):
        d=sample(); d["assessments"][0]["criteria"]["potential"]["evidence_refs"]=["CRE-V1"]
        self.assertIn("CRITERION_EVIDENCE_KIND",self.codes(d))
    def test_duplicate_evidence_id(self):
        d=sample(); d["evidence"][1]["evidence_id"]=d["evidence"][0]["evidence_id"]
        self.assertIn("EVIDENCE_ID_DUPLICATE",self.codes(d))
    def test_invalid_evidence_status(self):
        d=sample(); d["evidence"][0]["status"]="VERIFIED"
        self.assertIn("EVIDENCE_STATUS",self.codes(d))
    def test_weights_missing_criterion(self):
        d=sample(); del d["evaluation_brief"]["weights"]["potential"]
        self.assertIn("WEIGHTS_FIELDS",self.codes(d))
    def test_weights_do_not_sum_to_100(self):
        d=sample(); d["evaluation_brief"]["weights"]["potential"]=10
        self.assertIn("WEIGHTS_TOTAL",self.codes(d))
    def test_zero_weight_rejected(self):
        d=sample(); d["evaluation_brief"]["weights"]["originality"]=0
        self.assertIn("WEIGHTS_TOTAL",self.codes(d))
    def test_rating_limitations_required(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["limitations"]=[]
        self.assertIn("RATING_LIMITATIONS",self.codes(d))
    def test_evaluator_and_reviewer_must_differ(self):
        d=sample(); d["reviewer"]=d["evaluator"]
        self.assertIn("REVIEWER_INDEPENDENCE",self.codes(d))
    def test_tradeoffs_required(self):
        d=sample(); d["assessments"][0]["tradeoffs"]=[]
        self.assertIn("ASSESSMENT_NOTES",self.codes(d))
    def test_no_automatic_selection(self):
        out=compile_concept_evaluation(sample())
        self.assertEqual(out["selection_status"],"NOT_SELECTED")
        self.assertTrue(out["decision_support_only"])
    def test_no_automatic_approval(self):
        self.assertEqual(compile_concept_evaluation(sample())["approval_status"],"NOT_APPROVED")
    def test_scores_are_not_ranking(self):
        out=compile_concept_evaluation(sample())
        self.assertNotIn("ranking",out)
        self.assertNotIn("winner",out)
    def test_weighted_score_calculation(self):
        d=sample(); d["assessments"][0]["criteria"]["originality"]["score"]=4
        self.assertEqual(compile_concept_evaluation(d)["comparison_rows"][0]["weighted_score_0_to_100"],65.0)
    def test_rows_are_sorted_by_variant_id(self):
        d=sample(); d["assessments"].reverse()
        self.assertEqual([x["variant_id"] for x in compile_concept_evaluation(d)["comparison_rows"]],["V1","V2","V3"])
    def test_input_is_not_mutated(self):
        d=sample(); before=copy.deepcopy(d); compile_concept_evaluation(d)
        self.assertEqual(d,before)

    def test_non_object_input_rejected(self):
        with self.assertRaises(ValueError): compile_concept_evaluation(None)

    def test_non_string_evidence_kind(self):
        d=sample();d["evidence"][0]["kind"]=["COMPARATOR"]
        self.assertIn("EVIDENCE_KIND",self.codes(d))
    def test_non_string_evidence_status(self):
        d=sample();d["evidence"][0]["status"]=["SYNTHETIC"]
        self.assertIn("EVIDENCE_STATUS",self.codes(d))
    def test_non_string_rating_confidence(self):
        d=sample();d["assessments"][0]["criteria"]["originality"]["confidence"]=["low"]
        self.assertIn("CONFIDENCE_INVALID",self.codes(d))
    def test_non_string_assessment_variant_id(self):
        d=sample();d["assessments"][0]["variant_id"]=["V1"]
        self.assertIn("ASSESSMENT_VARIANT",self.codes(d))

if __name__ == "__main__":
    unittest.main()
