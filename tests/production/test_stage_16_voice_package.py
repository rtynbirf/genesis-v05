import unittest
from GENESIS.production.stages.stage_16_voice_package import build_voice_package,validate_voice_inputs

def art(i): return {"artifact_id":i,"uri":"voice/"+i,"description":i,"version":"1"}
def payload():
    roles={"NARRATOR":"Narrator","CHILD_A":"Curious child"}
    p={"voice_roles":roles,"voice_requirements":{r:{"range":"specified","qualities":"warm and clear"} for r in roles},
    "casting":{r:{"candidates":["performer-1"]} for r in roles},
    "auditions":{r:{"selected_audition":"AUD-"+r} for r in roles},
    "cast_selection":{r:"performer-1" for r in roles},
    "pronunciation_guide":art("PRON"),"final_lines":art("LINES"),"narration_text":art("NARRATION"),
    "performance_direction":art("DIRECTION"),"recording_script":art("RECORDING-SCRIPT"),
    "recording_setup":{"studio":"Studio A","sample_rate":"48kHz"},
    "microphone_setup":{"microphone":"studio condenser","distance":"20cm"},
    "signal_check":{"result":"pass","operator":"engineer","notes":"Peak levels safe"},
    "room_acoustics_check":{"result":"pass","operator":"engineer","notes":"Controlled reflections"},
    "noise_floor_check":{"result":"pass","operator":"engineer","notes":"Noise floor acceptable"}}
    for f in ("dialogue_recordings","alternate_line_recordings","emotional_performance_recordings","vocalizations","group_recordings","additional_voice_materials"):
        p[f]=[{"recording_id":f+"-01","role_id":"NARRATOR","uri":"takes/"+f+".wav","take_id":"T01"}]
    p.update({"performance_direction_log":[{"entry_id":"D-1","director":"voice director","notes":"Gentle curious delivery"}],
    "take_selection":[{"recording_id":"dialogue_recordings-01","decision":"select","reason":"Best emotional clarity"}],
    "technical_rejections":[{"recording_id":"bad-take","reason":"Clipping"}],
    "dialogue_edits":[{"edit_id":"E-1","recording_id":"dialogue_recordings-01","operation":"trim leading silence"}],
    "line_sync":{"result":"pass","method":"animatic timecode","notes":"Lines aligned to picture"},
    "dialogue_edit":art("DIALOGUE-EDIT"),"voice_library":art("VOICE-LIBRARY"),
    "approval":{"approved":False,"approver":"director","decision_id":"VOICE-411"}})
    return p

class Stage16Tests(unittest.TestCase):
    def test_complete_voice_package_waits_for_approval(self):
        r=build_voice_package(payload(),script_package_sha256="a"*64,animatic_package_sha256="b"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(383,412))); self.assertEqual(len(r["sha256"]),64)
    def test_each_role_requires_audition_and_cast_decision(self):
        p=payload(); p["auditions"].pop("CHILD_A")
        self.assertTrue(any(x["code"]=="ROLE_COVERAGE_MISMATCH" and x.field=="auditions" for x in validate_voice_inputs(p)))
    def test_recordings_must_reference_defined_roles(self):
        p=payload(); p["dialogue_recordings"][0]["role_id"]="UNKNOWN"
        self.assertTrue(any(x["code"]=="UNKNOWN_ROLE_REFERENCE" for x in validate_voice_inputs(p)))
    def test_failed_noise_floor_blocks_approval(self):
        p=payload(); p["approval"]["approved"]=True; p["noise_floor_check"]["result"]="fail"
        self.assertTrue(any(x["code"]=="RECORDING_ENVIRONMENT_FAILED" for x in validate_voice_inputs(p)))
    def test_upstream_hashes_required(self):
        r=build_voice_package(payload(),script_package_sha256="bad",animatic_package_sha256="b"*64)
        self.assertEqual(r["status"],"NEEDS_INPUT")
if __name__=="__main__": unittest.main()
