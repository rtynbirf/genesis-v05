import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_009_artistic_concept.py");S=importlib.util.spec_from_file_location("item009",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
C={k:"Defined "+k for k in M.FIELDS}
BASE={"artistic_concept":{"concept_title":"The Curious Garden","concept_statement":"A warm visual journey where curiosity turns everyday nature into discovery.",**C,"coherence_rationale":"Every element supports curiosity and wonder.","genre_alignment":"Adventure with educational elements.","audience_alignment":"Gentle pacing and clear visual storytelling for the target age.","originality_reviewed":True,"reference_rights_reviewed":True}}
class ArtisticConceptTests(unittest.TestCase):
 def test_complete_concept_ready(self):self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_empty_concept_needs_input(self):self.assertEqual(M.classify({"artistic_concept":{}}).status,"NEEDS_INPUT")
 def test_missing_core_idea_needs_input(self):
  b={"artistic_concept":{**BASE["artistic_concept"],"core_idea":None}};self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_missing_visual_language_needs_input(self):
  b={"artistic_concept":{**BASE["artistic_concept"],"visual_language":None}};self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_missing_coherence_needs_input(self):
  b={"artistic_concept":{**BASE["artistic_concept"],"coherence_rationale":None}};self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_missing_genre_alignment_needs_input(self):
  b={"artistic_concept":{**BASE["artistic_concept"],"genre_alignment":None}};self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_missing_originality_review_needs_input(self):
  b={"artistic_concept":{**BASE["artistic_concept"],"originality_reviewed":False}};self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_missing_reference_rights_review_needs_input(self):
  b={"artistic_concept":{**BASE["artistic_concept"],"reference_rights_reviewed":False}};self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_valid_approval_locks(self):
  b={"artistic_concept":{**BASE["artistic_concept"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}};self.assertEqual(M.classify(b).status,"LOCKED")
 def test_invalid_flag_rejected(self):
  b={"artistic_concept":{**BASE["artistic_concept"],"originality_reviewed":"yes"}}
  with self.assertRaises(ValueError):M.classify(b)
if __name__=="__main__":unittest.main()
