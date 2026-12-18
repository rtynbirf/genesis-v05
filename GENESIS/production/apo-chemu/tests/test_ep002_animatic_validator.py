import json
import tempfile
import unittest
from pathlib import Path
from ep002_animatic_validator import validate

class EP002TimelineTests(unittest.TestCase):
    def setUp(self):
        self.root=Path(tempfile.mkdtemp())
        voice_names=[f"v{i:02}.wav" for i in range(1,31)]
        groups=[voice_names[0:4],voice_names[4:8],voice_names[8:12],voice_names[12:16],
                voice_names[16:20],voice_names[20:25],voice_names[25:27],voice_names[27:30]]
        self.timeline={
          "episode_id":"apo-chemu-002","duration":{"core_sec":230,"total_sec":260},
          "scenes":[{"id":f"S{i:02}","start_sec":(i-1)*10,"end_sec":i*10,"duration_sec":10,
            "voice_assets":groups[i-1],"editorial_visual_beats":[f"S{i:02}_VB01"],
            "required_visual_assets":[f"assets/visual/ep002/S{i:02}.png"]} for i in range(1,9)],
          "series_mark":{"start_sec":80,"end_sec":110,"duration_sec":30,
            "music_asset":"assets/audio/system/jingle.wav",
            "required_visual_assets":["assets/visual/ep002/mark.png"]}}
        # use 8 scenes with canonical test timeline durations 10s each
    def test_missing_visuals_block_render_but_not_timeline_or_audio(self):
        for i in range(1,9):
            p=self.root/"assets/audio/ep002"/f"v{i:02}.wav";p.parent.mkdir(parents=True,exist_ok=True);p.touch()
        p=self.root/"assets/audio/system/jingle.wav";p.parent.mkdir(parents=True,exist_ok=True);p.touch()
        self.timeline["duration"]={"core_sec":80,"total_sec":110}
        report=validate(self.root,self.timeline)
        self.assertTrue(report["timeline_valid"])
        self.assertTrue(report["audio_ready"])
        self.assertFalse(report["visual_ready"])
        self.assertFalse(report["render_authorized"])
    def test_rejects_timing_gap(self):
        self.timeline["scenes"][1]["start_sec"]=11
        report=validate(self.root,self.timeline)
        self.assertFalse(report["timeline_valid"])

if __name__=="__main__": unittest.main()
