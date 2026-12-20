"""Contract tests for GEN-PROD-063 dramatic potential compiler."""
import copy
import unittest
from item_063_dramatic_potential import CRITERIA, _sha, compile_dramatic_potential, validate_dramatic_potential

def variant(i,premise):
    return {"variant_id":f"V{i}","working_title":f"Concept {i}","core_premise":premise,"central_idea":f"Idea {i}",
    "theme_expression":f"Theme {i}","protagonist":f"Hero {i}","protagonist_goal":f"Goal {i}","opposing_force":f"Opposition {i}",
    "central_conflict":f"Conflict {i}","world_and_setting":f"World {i}","distinctive_mechanism":f"Mechanism {i}",
    "emotional_promise":f"Emotion {i}","visual_promise":f"Visual {i}","logline":f"Logline {i}",
    "story_direction":f"Direction {i}","ending_direction":f"Ending {i}","tradeoffs":f"Tradeoffs {i}",
    "departure_from_source":f"Departure {i}"}

def package():
    p={"item_id":"GEN-PROD-060","project_id":"TEST-PROJECT","upstream_synopsis_sha256":"a"*64,
    "source_synopsis_title":"The Last Gate","variant_brief":{"creative_goal":"Compare three flood-story concepts.",
    "non_negotiable_elements":"A river crisis and collective choice.","permitted_change_space":"Hero, genre and dramatic engine.",
    "target_audience":"Family audience.","format":"Animated special.","constraints":"No unsupported claims.",
    "variant_count_rationale":"Three distinct dramatic engines."},"variant_count":3,
    "variants":[variant(1,"A novice engineer unites rival families to open a floodgate."),
    variant(2,"A radio host restores a silenced flood warning network."),
    variant(3,"Two siblings evacuate a floating market before a river changes course.")],
    "comparison_dimensions":["idea","theme","hero","conflict"],"author":"WP01","independent_reviewer":"QA",
    "selection_status":"NOT_SELECTED","approval_status":"NOT_APPROVED","review_gates":["Human selection required."],
    "guardrails":["No automatic selection."]}
    p["variants_sha256"]=_sha(p)
    return p

def evidence_records():
    out=[]
    for i in range(1,4):
        for prefix,kind in (("CON","CONCEPT_MATERIAL"),("CONFLICT","CONFLICT_ANALYSIS"),("STORY","STORY_STRUCTURE"),
                            ("CHAR","CHARACTER_ANALYSIS"),("THEME","THEME_ANALYSIS")):
            out.append({"evidence_id":f"{prefix}-V{i}","kind":kind,"source":f"fixture://{prefix.lower()}/v{i}",
            "description":f"Synthetic {kind} evidence for V{i}.","status":"SYNTHETIC",
            "limitations":["Synthetic fixture; no real dramaturgical research or script test."]})
    return out

def assessment(i):
    refs={"conflict_definition":[f"CONFLICT-V{i}",f"CON-V{i}"],
    "protagonist_agency":[f"CHAR-V{i}",f"CON-V{i}"],
    "stakes_and_consequences":[f"CONFLICT-V{i}",f"STORY-V{i}"],
    "escalation_capacity":[f"STORY-V{i}",f"CONFLICT-V{i}"],
    "character_change":[f"CHAR-V{i}",f"THEME-V{i}"],
    "resolution_potential":[f"STORY-V{i}",f"THEME-V{i}"]}
    criteria={c:{"score":3,"rationale":f"Provisional {c} assessment for V{i}.","evidence_refs":refs[c],
    "confidence":"low","limitations":["Synthetic evidence; human dramaturgical review required."]} for c in CRITERIA}
    return {"variant_id":f"V{i}","dramatic_engine":f"Conflict engine for V{i}: goal, opposition and escalating choices.",
    "criteria":criteria,"failure_modes":[f"Potential dramatic failure for V{i}."],
    "revision_levers":[f"Strengthen the opposition and consequences for V{i}."],
    "open_questions":[f"What irreversible choice changes V{i}'s story?"]}

def sample():
    return {"concept_variants_package":package(),"evaluation_brief":{"format":"Animated feature","target_audience":"Family audience",
    "story_scope":"Feature-length central story","constraints":"No approved runtime, budget or production design",
    "evaluation_horizon":"Concept-stage dramaturgical assessment only"},"evidence":evidence_records(),
    "assessments":[assessment(1),assessment(2),assessment(3)],"evaluator":"Writer A","reviewer":"Editor B"}

class DramaticPotential063Tests(unittest.TestCase):
    def codes(self,d): return {x["code"] for x in validate_dramatic_potential(d)}
    def test_valid(self): self.assertEqual(compile_dramatic_potential(sample())["item_id"],"GEN-PROD-063")
    def test_deterministic_hash(self): self.assertEqual(compile_dramatic_potential(sample())["dramatic_potential_sha256"],compile_dramatic_potential(sample())["dramatic_potential_sha256"])
    def test_upstream_hash_bound(self): self.assertEqual(compile_dramatic_potential(sample())["concept_variants_sha256"],sample()["concept_variants_package"]["variants_sha256"])
    def test_hash_tamper(self):
        d=sample();d["concept_variants_package"]["variants"][0]["working_title"]="changed"
        self.assertIn("HASH_MISMATCH",self.codes(d))
    def test_wrong_upstream(self):
        d=sample();d["concept_variants_package"]["item_id"]="GEN-PROD-059"
        self.assertIn("UPSTREAM_ID",self.codes(d))
    def test_selected_package_rejected(self):
        d=sample();d["concept_variants_package"]["selection_status"]="SELECTED"
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_STATE",self.codes(d))
    def test_two_variants_rejected(self):
        d=sample();d["concept_variants_package"]["variants"]=d["concept_variants_package"]["variants"][:2];d["concept_variants_package"]["variant_count"]=2
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANTS_REQUIRED",self.codes(d))
    def test_duplicate_variant_id(self):
        d=sample();d["concept_variants_package"]["variants"][1]["variant_id"]="V1"
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANT_DUPLICATE",self.codes(d))
    def test_missing_variant_field(self):
        d=sample();del d["concept_variants_package"]["variants"][0]["logline"]
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("VARIANT_FIELDS",self.codes(d))
    def test_bad_brief(self):
        d=sample();del d["evaluation_brief"]["story_scope"]
        self.assertIn("BRIEF_FIELDS",self.codes(d))
    def test_missing_evidence(self):
        d=sample();d["evidence"]=[]
        self.assertIn("EVIDENCE_REQUIRED",self.codes(d))
    def test_duplicate_evidence(self):
        d=sample();d["evidence"][1]["evidence_id"]=d["evidence"][0]["evidence_id"]
        self.assertIn("EVIDENCE_DUPLICATE",self.codes(d))
    def test_bad_evidence_kind(self):
        d=sample();d["evidence"][0]["kind"]="UNSUPPORTED"
        self.assertIn("EVIDENCE_KIND",self.codes(d))
    def test_bad_evidence_status(self):
        d=sample();d["evidence"][0]["status"]="VERIFIED"
        self.assertIn("EVIDENCE_STATUS",self.codes(d))
    def test_missing_evidence_source(self):
        d=sample();d["evidence"][0]["source"]=""
        self.assertIn("EVIDENCE_TEXT",self.codes(d))
    def test_missing_evidence_limitations(self):
        d=sample();d["evidence"][0]["limitations"]=[]
        self.assertIn("EVIDENCE_LIMITATIONS",self.codes(d))
    def test_missing_assessment(self):
        d=sample();d["assessments"].pop()
        self.assertIn("ASSESSMENT_COVERAGE",self.codes(d))
    def test_unknown_assessment_variant(self):
        d=sample();d["assessments"][0]["variant_id"]="V99"
        self.assertIn("ASSESSMENT_VARIANT",self.codes(d))
    def test_duplicate_assessment(self):
        d=sample();d["assessments"][1]["variant_id"]="V1"
        self.assertIn("ASSESSMENT_DUPLICATE",self.codes(d))
    def test_missing_criterion(self):
        d=sample();del d["assessments"][0]["criteria"]["character_change"]
        self.assertIn("CRITERIA_FIELDS",self.codes(d))
    def test_extra_criterion(self):
        d=sample();d["assessments"][0]["criteria"]["audience_fit"]=d["assessments"][0]["criteria"]["character_change"]
        self.assertIn("CRITERIA_FIELDS",self.codes(d))
    def test_score_below_zero(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["score"]=-1
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_score_above_five(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["score"]=6
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_boolean_score(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["score"]=True
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_missing_rationale(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["rationale"]=""
        self.assertIn("RATIONALE_REQUIRED",self.codes(d))
    def test_bad_confidence(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["confidence"]="certain"
        self.assertIn("CONFIDENCE_INVALID",self.codes(d))
    def test_missing_evidence_refs(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["evidence_refs"]=[]
        self.assertIn("RATING_EVIDENCE",self.codes(d))
    def test_dangling_evidence(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["evidence_refs"]=["NOPE"]
        self.assertIn("EVIDENCE_DANGLING",self.codes(d))
    def test_required_evidence_kind(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["evidence_refs"]=["CHAR-V1","CON-V1"]
        self.assertIn("EVIDENCE_KIND_REQUIRED",self.codes(d))
    def test_rating_limitations(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["limitations"]=[]
        self.assertIn("RATING_LIMITATIONS",self.codes(d))
    def test_dramatic_engine_required(self):
        d=sample();d["assessments"][0]["dramatic_engine"]=""
        self.assertIn("ENGINE_REQUIRED",self.codes(d))
    def test_failure_modes_required(self):
        d=sample();d["assessments"][0]["failure_modes"]=[]
        self.assertIn("ASSESSMENT_NOTES",self.codes(d))
    def test_revision_levers_required(self):
        d=sample();d["assessments"][0]["revision_levers"]=[]
        self.assertIn("ASSESSMENT_NOTES",self.codes(d))
    def test_open_questions_required(self):
        d=sample();d["assessments"][0]["open_questions"]=[]
        self.assertIn("ASSESSMENT_NOTES",self.codes(d))
    def test_reviewer_independence(self):
        d=sample();d["reviewer"]=d["evaluator"]
        self.assertIn("REVIEWER_INDEPENDENCE",self.codes(d))
    def test_no_automatic_selection(self):
        out=compile_dramatic_potential(sample())
        self.assertEqual(out["selection_status"],"NOT_SELECTED")
        self.assertNotIn("ranking",out)
    def test_no_automatic_approval(self): self.assertEqual(compile_dramatic_potential(sample())["approval_status"],"NOT_APPROVED")
    def test_score_arithmetic(self): self.assertEqual(compile_dramatic_potential(sample())["assessment_rows"][0]["dramatic_potential_index_0_100"],60.0)
    def test_rows_sorted(self):
        d=sample();d["assessments"].reverse()
        self.assertEqual([x["variant_id"] for x in compile_dramatic_potential(d)["assessment_rows"]],["V1","V2","V3"])
    def test_input_immutable(self):
        d=sample();before=copy.deepcopy(d);compile_dramatic_potential(d)
        self.assertEqual(d,before)

    def test_missing_project_id(self):
        d=sample();d["concept_variants_package"]["project_id"]=""
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("PROJECT_REQUIRED",self.codes(d))
    def test_non_string_evidence_kind(self):
        d=sample();d["evidence"][0]["kind"]=["CONFLICT_ANALYSIS"]
        self.assertIn("EVIDENCE_KIND",self.codes(d))
    def test_non_string_evidence_status(self):
        d=sample();d["evidence"][0]["status"]=["SYNTHETIC"]
        self.assertIn("EVIDENCE_STATUS",self.codes(d))
    def test_non_string_variant_id(self):
        d=sample();d["assessments"][0]["variant_id"]=["V1"]
        self.assertIn("ASSESSMENT_VARIANT",self.codes(d))
    def test_non_string_confidence(self):
        d=sample();d["assessments"][0]["criteria"]["conflict_definition"]["confidence"]=["low"]
        self.assertIn("CONFIDENCE_INVALID",self.codes(d))

if __name__=="__main__": unittest.main()
