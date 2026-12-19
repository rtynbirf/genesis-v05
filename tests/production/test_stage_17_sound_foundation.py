import unittest
from GENESIS.production.stages.stage_17_sound_foundation import build_sound_foundation_package,validate_sound_inputs

def art(i): return {"artifact_id":i,"uri":"sound/"+i,"description":i,"version":"1"}
def payload():
    p={"temp_sound_edit":art("TEMP-EDIT"),"scene_atmospheres":{"SC-01":{"ambience":"quiet laboratory"},"SC-02":{"ambience":"garden birds"}},
    "sound_accents":{"ACC-01":{"cue_id":"ACC-01","scene_id":"SC-01","description":"discovery sparkle"}},
    "temp_music_concept":art("MUSIC-CONCEPT"),
    "music_entries":{"MUS-IN":{"cue_id":"MUS-IN","scene_id":"SC-01","description":"curiosity motif"}},
    "music_exits":{"MUS-OUT":{"cue_id":"MUS-OUT","scene_id":"SC-02","description":"gentle resolve"}},
    "sound_transitions":{"TR-01":{"cue_id":"TR-01","scene_id":"SC-01","description":"soft tonal bridge"}},
    "location_acoustics":{"SC-01":{"reverb":"short","space":"small interior"},"SC-02":{"reverb":"open","space":"exterior"}},
    "sound_design":art("SOUND-DESIGN"),"sound_cue_sheet":art("CUE-SHEET"),
    "animatic_sync":{"result":"pass","method":"animatic timecode","notes":"All cues aligned"},
    "sound_story_review":{"result":"pass","reviewer":"sound director","notes":"Supports story and emotional arc"},
    "approval":{"approved":False,"approver":"director","decision_id":"SOUND-424"}}
    return p

class Stage17Tests(unittest.TestCase):
    def test_complete_sound_package_waits_for_approval(self):
        r=build_sound_foundation_package(payload(),voice_package_sha256="a"*64,animatic_package_sha256="b"*64,environment_package_sha256="c"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(412,425))); self.assertEqual(len(r["sha256"]),64)
    def test_acoustics_cover_all_scenes(self):
        p=payload(); p["location_acoustics"].pop("SC-02")
        self.assertTrue(any(x["code"]=="SCENE_COVERAGE_MISMATCH" for x in validate_sound_inputs(p)))
    def test_unknown_scene_cue_is_rejected(self):
        p=payload(); p["music_entries"]["MUS-IN"]["scene_id"]="SC-X"
        self.assertTrue(any(x["code"]=="UNKNOWN_SCENE_REFERENCE" for x in validate_sound_inputs(p)))
    def test_failed_sync_blocks_approval(self):
        p=payload(); p["approval"]["approved"]=True; p["animatic_sync"]["result"]="fail"
        self.assertTrue(any(x["code"]=="SYNC_FAILED" for x in validate_sound_inputs(p)))
    def test_upstream_evidence_required(self):
        r=build_sound_foundation_package(payload(),voice_package_sha256="bad",animatic_package_sha256="b"*64,environment_package_sha256="c"*64)
        self.assertEqual(r["status"],"NEEDS_INPUT")
if __name__=="__main__": unittest.main()
