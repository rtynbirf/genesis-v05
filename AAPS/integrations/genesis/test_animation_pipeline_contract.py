import unittest
from validate_animation_pipeline_contract import validate
class AnimationPipelineContractTests(unittest.TestCase):
 def test_studio_pipeline_contract_is_complete_and_fail_closed(self):
  self.assertEqual(validate(),[])
if __name__=="__main__":unittest.main()
