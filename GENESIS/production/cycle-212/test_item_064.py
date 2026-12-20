"""Contract tests for GEN-PROD-064 visual potential."""
import copy
import unittest
from item_064_visual_potential import CRITERIA, CHECKS, _sha, assess_visual_potential

def variant(i):
    return {"variant_id":f"V{i}","working_title":f"Concept {i}","core_premise":f"Premise {i}","central_idea":f"Idea {i}",
    "theme_expression":f"Theme {i}","protagonist":f"Hero {i}","protagonist_goal":f"Goal {i}","opposing_force":f"Opposition {i}",
    "central_conflict":f"Conflict {i}","world_and_setting":f"World {i}","distinctive_mechanism":f"Mechanism {i}",
    "emotional_promise":f"Emotion {i}","visual_promise":f"Visual {i}","logline":f"Logline {i}",
    "story_direction":f"Direction {i}","ending_direction":f"Ending {i}","tradeoffs":f"Tradeoffs {i}",
    "departure_from_source":f"Departure {i}"}

def package():
    p={"item_id":"GEN-PROD-060","project_id":"P1","upstream_synopsis_sha256":"a"*64,"source_synopsis_title":"Source",
    "variant_brief":{"creative_goal":"Create a visual story.","non_negotiable_elements":"A central conflict.",
    "permitted_change_space":"Visual language and staging.","target_audience":"Family audience.","format":"Animation.",
    "constraints":"Budget unknown.","variant_count_rationale":"Three concepts."},"variant_count":3,
    "variants":[variant(1),variant(2),variant(3)],"comparison_dimensions":["visual promise"],"author":"WP01",
    "independent_reviewer":"QA","selection_status":"NOT_SELECTED","approval_status":"NOT_APPROVED",
    "review_gates":["Human review."],"guardrails":["No automatic selection."]}
    p["variants_sha256"]=_sha(p)
    return p

def evidence():
    return [
    {"evidence_id":"E-DESIGN","kind":"DESIGN_TARGET","source":"fixture://design","description":"Synthetic design target.","status":"SYNTHETIC","limitations":["Not actual design work."]},
    {"evidence_id":"E-SCENE","kind":"VISUAL_SCENE","source":"fixture://scene","description":"Synthetic visual scene.","status":"SYNTHETIC","limitations":["Not a storyboard."]},
    {"evidence_id":"E-REF","kind":"VISUAL_REFERENCE","source":"fixture://reference","description":"Synthetic reference.","status":"SYNTHETIC","limitations":["Not a licensed reference."]},
    {"evidence_id":"E-STYLE","kind":"STYLE_REVIEW","source":"fixture://style","description":"Synthetic style review.","status":"SYNTHETIC","limitations":["No art director review."]},
    {"evidence_id":"E-PROD","kind":"PRODUCTION_ESTIMATE","source":"fixture://production","description":"Synthetic production estimate.","status":"SYNTHETIC","limitations":["No real quote or schedule."]}]

def rating(refs):
    return {"score":3,"rationale":"Provisional visual assessment.","evidence_refs":refs,"confidence":"low","limitations":["Synthetic evidence; human review required."]}

def sample():
    return {"concept_variants_package":package(),"project_id":"P1","work_title":"Concept 1","concept_id":"V1",
    "visual_direction_id":"VD-1","format":"Animated feature","facilitator_id":"ART","reviewer_id":"QA",
    "team_member_ids":["ART","QA","PRODUCER"],"prepared_on":"2026-12-20",
    "visual_direction":{"style_description":"Stylized 2D with layered depth.","visual_world":"River town.",
    "palette_direction":"Cool river palette with warm focal accents.","composition_principles":"Clear silhouettes and readable staging.",
    "reference_summary":"Synthetic references only."},
    "design_targets":[{"target_id":"CHAR-1","target_type":"character","visual_description":"Distinct silhouette and costume.","design_evidence_ref":"E-DESIGN"}],
    "visual_scenes":[{"scene_id":"SC-1","dramatic_purpose":"Reveal the scale of the flood.","visual_action":"Water rises around the town.","audience_read":"Immediate danger is clear.","visual_evidence_ref":"E-SCENE"}],
    "production_constraints":["Budget unknown.","Schedule not approved."],"evidence_register":evidence(),
    "ratings":{"visual_identity":rating(["E-REF","E-DESIGN"]),"style_coherence":rating(["E-REF","E-STYLE"]),
    "visual_storytelling":rating(["E-SCENE"]),"character_environment_design":rating(["E-DESIGN"]),
    "color_and_composition":rating(["E-REF","E-STYLE"]),"recognizability":rating(["E-REF","E-DESIGN"]),
    "animation_realizability":rating(["E-PROD"])},
    "validation_checks":{k:"not_assessed" for k in CHECKS},
    "decision":{"approved":False,"approved_by":"","approved_at":"","decision_ref":""}}

class VisualPotential064Tests(unittest.TestCase):
    def codes(self,d): return {x["code"] for x in assess_visual_potential(d)["errors"]}
    def test_valid(self): self.assertEqual(assess_visual_potential(sample())["status"],"IN_DEVELOPMENT")
    def test_hash_tamper(self):
        d=sample();d["concept_variants_package"]["variants"][0]["working_title"]="changed"
        self.assertIn("HASH_MISMATCH",self.codes(d))
    def test_wrong_upstream(self):
        d=sample();d["concept_variants_package"]["item_id"]="GEN-PROD-059"
        self.assertIn("UPSTREAM_ID",self.codes(d))
    def test_selected_package(self):
        d=sample();d["concept_variants_package"]["selection_status"]="SELECTED"
        d["concept_variants_package"]["variants_sha256"]=_sha({k:v for k,v in d["concept_variants_package"].items() if k!="variants_sha256"})
        self.assertIn("UPSTREAM_STATE",self.codes(d))
    def test_unknown_concept(self):
        d=sample();d["concept_id"]="V99"
        self.assertIn("CONCEPT_LINK",self.codes(d))
    def test_project_mismatch(self):
        d=sample();d["project_id"]="P2"
        self.assertIn("PROJECT_LINK",self.codes(d))
    def test_title_mismatch(self):
        d=sample();d["work_title"]="Wrong title"
        self.assertIn("TITLE_LINK",self.codes(d))
    def test_facilitator_not_in_team(self):
        d=sample();d["facilitator_id"]="OUTSIDE"
        self.assertIn("FACILITATOR_TEAM",self.codes(d))
    def test_reviewer_independence(self):
        d=sample();d["reviewer_id"]="ART"
        self.assertIn("REVIEWER_INDEPENDENCE",self.codes(d))
    def test_duplicate_team(self):
        d=sample();d["team_member_ids"].append("ART")
        self.assertIn("TEAM_DUPLICATE",self.codes(d))
    def test_direction_field_required(self):
        d=sample();d["visual_direction"]["palette_direction"]=""
        self.assertIn("DIRECTION_REQUIRED",self.codes(d))
    def test_target_evidence_must_resolve(self):
        d=sample();d["design_targets"][0]["design_evidence_ref"]="NOPE"
        self.assertIn("TARGET_EVIDENCE",self.codes(d))
    def test_duplicate_target_id(self):
        d=sample();d["design_targets"].append(dict(d["design_targets"][0]))
        self.assertIn("TARGET_DUPLICATE",self.codes(d))
    def test_scene_evidence_must_resolve(self):
        d=sample();d["visual_scenes"][0]["visual_evidence_ref"]="NOPE"
        self.assertIn("SCENE_EVIDENCE",self.codes(d))
    def test_duplicate_scene_id(self):
        d=sample();d["visual_scenes"].append(dict(d["visual_scenes"][0]))
        self.assertIn("SCENE_DUPLICATE",self.codes(d))
    def test_duplicate_evidence_id(self):
        d=sample();d["evidence_register"].append(dict(d["evidence_register"][0]))
        self.assertIn("EVIDENCE_DUPLICATE",self.codes(d))
    def test_invalid_evidence_status(self):
        d=sample();d["evidence_register"][0]["status"]="VERIFIED"
        self.assertIn("EVIDENCE_STATUS",self.codes(d))
    def test_evidence_register_required(self):
        d=sample();d["evidence_register"]=[]
        self.assertIn("EVIDENCE_REQUIRED",self.codes(d))
    def test_production_constraints_required(self):
        d=sample();d["production_constraints"]=[]
        self.assertIn("CONSTRAINTS_REQUIRED",self.codes(d))
    def test_missing_rating(self):
        d=sample();del d["ratings"]["visual_identity"]
        self.assertIn("RATINGS_FIELDS",self.codes(d))
    def test_score_range(self):
        d=sample();d["ratings"]["visual_identity"]["score"]=6
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_boolean_score(self):
        d=sample();d["ratings"]["visual_identity"]["score"]=True
        self.assertIn("SCORE_RANGE",self.codes(d))
    def test_missing_rationale(self):
        d=sample();d["ratings"]["visual_identity"]["rationale"]=""
        self.assertIn("RATIONALE_REQUIRED",self.codes(d))
    def test_bad_confidence(self):
        d=sample();d["ratings"]["visual_identity"]["confidence"]="certain"
        self.assertIn("CONFIDENCE_INVALID",self.codes(d))
    def test_missing_rating_refs(self):
        d=sample();d["ratings"]["visual_identity"]["evidence_refs"]=[]
        self.assertIn("RATING_EVIDENCE",self.codes(d))
    def test_dangling_rating_ref(self):
        d=sample();d["ratings"]["visual_identity"]["evidence_refs"]=["NOPE"]
        self.assertIn("EVIDENCE_DANGLING",self.codes(d))
    def test_wrong_rating_evidence_kind(self):
        d=sample();d["ratings"]["visual_storytelling"]["evidence_refs"]=["E-REF"]
        self.assertIn("EVIDENCE_KIND_REQUIRED",self.codes(d))
    def test_rating_limitations(self):
        d=sample();d["ratings"]["visual_identity"]["limitations"]=[]
        self.assertIn("RATING_LIMITATIONS",self.codes(d))
    def test_missing_check(self):
        d=sample();del d["validation_checks"]["visual_risks_reviewed"]
        self.assertIn("CHECKS_FIELDS",self.codes(d))
    def test_invalid_check_value(self):
        d=sample();d["validation_checks"]["visual_risks_reviewed"]="maybe"
        self.assertIn("CHECK_VALUE",self.codes(d))
    def test_checks_pass_ready_for_review(self):
        d=sample();d["validation_checks"]={k:"pass" for k in CHECKS}
        self.assertEqual(assess_visual_potential(d)["status"],"READY_FOR_REVIEW")
    def test_independent_approval(self):
        d=sample();d["validation_checks"]={k:"pass" for k in CHECKS}
        d["decision"]={"approved":True,"approved_by":"PRODUCER","approved_at":"2026-12-20","decision_ref":"DEC-1"}
        self.assertEqual(assess_visual_potential(d)["status"],"APPROVED")
    def test_facilitator_cannot_self_approve(self):
        d=sample();d["validation_checks"]={k:"pass" for k in CHECKS}
        d["decision"]={"approved":True,"approved_by":"ART","approved_at":"2026-12-20","decision_ref":"DEC-1"}
        self.assertIn("APPROVAL_GATE",self.codes(d))
    def test_reviewer_cannot_be_sole_approver(self):
        d=sample();d["validation_checks"]={k:"pass" for k in CHECKS}
        d["decision"]={"approved":True,"approved_by":"QA","approved_at":"2026-12-20","decision_ref":"DEC-1"}
        self.assertIn("APPROVAL_GATE",self.codes(d))
    def test_no_automatic_approval(self): self.assertEqual(assess_visual_potential(sample())["approval_status"],"NOT_APPROVED")
    def test_no_automatic_selection(self): self.assertEqual(assess_visual_potential(sample())["selection_status"],"NOT_SELECTED")
    def test_average_score(self): self.assertEqual(assess_visual_potential(sample())["average_score"],3.0)
    def test_deterministic_hash(self): self.assertEqual(assess_visual_potential(sample())["visual_potential_sha256"],assess_visual_potential(sample())["visual_potential_sha256"])
    def test_upstream_hash_bound(self): self.assertEqual(assess_visual_potential(sample())["concept_variants_sha256"],sample()["concept_variants_package"]["variants_sha256"])
    def test_input_immutable(self):
        d=sample();before=copy.deepcopy(d);assess_visual_potential(d)
        self.assertEqual(d,before)

    def test_non_object_package_fails_closed(self):
        d=sample();d["concept_variants_package"]="not-an-object"
        self.assertIn("UPSTREAM_PACKAGE",self.codes(d))
    def test_non_string_evidence_kind(self):
        d=sample();d["evidence_register"][0]["kind"]=["DESIGN_TARGET"]
        self.assertIn("EVIDENCE_KIND",self.codes(d))
    def test_non_string_target_reference(self):
        d=sample();d["design_targets"][0]["design_evidence_ref"]=["E-DESIGN"]
        self.assertIn("TARGET_EVIDENCE",self.codes(d))
    def test_non_string_scene_reference(self):
        d=sample();d["visual_scenes"][0]["visual_evidence_ref"]=["E-SCENE"]
        self.assertIn("SCENE_EVIDENCE",self.codes(d))
    def test_non_string_confidence(self):
        d=sample();d["ratings"]["visual_identity"]["confidence"]=["high"]
        self.assertIn("CONFIDENCE_INVALID",self.codes(d))
    def test_non_string_check_value(self):
        d=sample();d["validation_checks"]["visual_risks_reviewed"]=["pass"]
        self.assertIn("CHECK_VALUE",self.codes(d))
    def test_decision_must_be_boolean(self):
        d=sample();d["decision"]["approved"]="yes"
        self.assertIn("DECISION_BOOLEAN",self.codes(d))

if __name__=="__main__": unittest.main()
