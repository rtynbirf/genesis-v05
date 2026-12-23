import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item052",Path(__file__).with_name("item_052_central_idea.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def inputs():
 ideas=[]
 for n,(prem,obj,mode) in enumerate([("A courage test challenges a brave character protecting a fragile world","Explore courage","character_driven"),("A fragile world tests a brave character","Explore courage","world_driven"),("A brave choice changes a fragile world","Explore courage","conflict_driven")],1):
  ideas.append({"idea_id":f"IDEA-{n:03d}","premise":prem,"objective_anchor":obj,"generation_mode":mode,"development_status":"UNSELECTED_IDEA_SEED","research_basis":{"claim_id":"C-1"} if n==1 else None})
 return {"idea_package":{"item_id":"GEN-PROD-051","project_id":"P-1","approval_status":"NOT_APPROVED","ideas":ideas,"ideas_sha256":"abc"},"author":"WP01"}
class Tests(unittest.TestCase):
 def test_candidate_count(self):self.assertEqual(len(M.compile_central_idea(inputs())["central_idea_candidates"]),3)
 def test_ranked(self):self.assertEqual([x["rank"] for x in M.compile_central_idea(inputs())["central_idea_candidates"]],[1,2,3])
 def test_recommendation_is_top_rank(self):
  o=M.compile_central_idea(inputs());self.assertEqual(o["recommended_candidate_id"],o["central_idea_candidates"][0]["candidate_id"])
 def test_alternatives_preserved(self):self.assertEqual(len(M.compile_central_idea(inputs())["alternatives_preserved"]),2)
 def test_human_approval_required(self):self.assertEqual(M.compile_central_idea(inputs())["approval_status"],"NOT_APPROVED")
 def test_author_review_required(self):self.assertEqual(M.compile_central_idea(inputs())["decision_status"],"AUTHOR_REVIEW_REQUIRED")
 def test_research_anchor_component(self):
  o=M.compile_central_idea(inputs());c=next(x for x in o["central_idea_candidates"] if x["anchor_idea_id"]=="IDEA-001");self.assertEqual(c["score_components"]["research_anchor"],1.0)
 def test_objective_alignment_is_candidate_specific(self):
  o=M.compile_central_idea(inputs())
  a=next(x for x in o["central_idea_candidates"] if x["anchor_idea_id"]=="IDEA-001")
  b=next(x for x in o["central_idea_candidates"] if x["anchor_idea_id"]=="IDEA-002")
  self.assertGreater(a["score_components"]["objective_alignment_lexical"],b["score_components"]["objective_alignment_lexical"])
 def test_ranking_is_explicitly_heuristic(self):
  self.assertEqual(M.compile_central_idea(inputs())["recommendation_type"],"heuristic_triage_only")
 def test_no_research_anchor_component(self):
  d=inputs();d["idea_package"]["ideas"][0]["research_basis"]=None
  o=M.compile_central_idea(d);c=next(x for x in o["central_idea_candidates"] if x["anchor_idea_id"]=="IDEA-001");self.assertEqual(c["score_components"]["research_anchor"],0.0)
 def test_stable_hash(self):self.assertEqual(M.compile_central_idea(inputs())["central_idea_sha256"],M.compile_central_idea(inputs())["central_idea_sha256"])
 def test_input_hash_linked(self):self.assertEqual(M.compile_central_idea(inputs())["input_ideas_sha256"],"abc")
 def test_duplicate_ids_rejected(self):
  d=inputs();d["idea_package"]["ideas"][1]["idea_id"]="IDEA-001"
  with self.assertRaises(ValueError):M.compile_central_idea(d)
 def test_invalid_seed_status_rejected(self):
  d=inputs();d["idea_package"]["ideas"][0]["development_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_central_idea(d)
 def test_wrong_item_rejected(self):
  d=inputs();d["idea_package"]["item_id"]="GEN-PROD-050"
  with self.assertRaises(ValueError):M.compile_central_idea(d)
 def test_approved_package_rejected(self):
  d=inputs();d["idea_package"]["approval_status"]="APPROVED"
  with self.assertRaises(ValueError):M.compile_central_idea(d)
 def test_minimum_ideas(self):
  d=inputs();d["idea_package"]["ideas"]=d["idea_package"]["ideas"][:2]
  with self.assertRaises(ValueError):M.compile_central_idea(d)
 def test_exact_input_contract(self):
  d=inputs();d["extra"]=True
  with self.assertRaises(ValueError):M.compile_central_idea(d)
 def test_missing_premise(self):
  d=inputs();d["idea_package"]["ideas"][0]["premise"]=""
  with self.assertRaises(ValueError):M.compile_central_idea(d)
 def test_missing_objective(self):
  d=inputs();d["idea_package"]["ideas"][0]["objective_anchor"]=""
  with self.assertRaises(ValueError):M.compile_central_idea(d)
 def test_unique_candidate_ids(self):
  o=M.compile_central_idea(inputs());self.assertEqual(len({x["candidate_id"] for x in o["central_idea_candidates"]}),3)
 def test_score_range(self):
  self.assertTrue(all(0<=x["score"]<=1 for x in M.compile_central_idea(inputs())["central_idea_candidates"]))
if __name__=="__main__":unittest.main()
