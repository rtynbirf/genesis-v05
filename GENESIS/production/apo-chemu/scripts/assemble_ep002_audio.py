#!/usr/bin/env python3
"""Build EP002 dialogue/effects/music stems and full-length audio assembly."""
from pathlib import Path
from pydub import AudioSegment
from pydub.effects import normalize, compress_dynamic_range
import json

ROOT = Path("GENESIS/production/apo-chemu/assets/audio")
EP = ROOT / "ep002"
OUT = Path("dist/ep002")
DURATION_MS = 260_000
SCENES = {
    1: (0, 18_000), 2: (18_000, 42_000), 3: (42_000, 82_000),
    4: (82_000, 120_000), 5: (120_000, 162_000),
    6: (162_000, 188_000), 7: (188_000, 212_000), 8: (212_000, 230_000),
}
CUES = [
("v01_s1_tim.wav",1,0),("v02_s1_mira.wav",1,5_000),("v03_s1_tim.wav",1,11_000),
("v04_s2_mira.wav",2,0),("v05_s2_tim.wav",2,5_000),("v06_s2_bip.wav",2,11_000),("v07_s2_mira.wav",2,17_000),
("v08_s3_tim.wav",3,0),("v09_s3_bip.wav",3,7_000),("v10_s3_tim.wav",3,16_000),("v11_s3_mira.wav",3,27_000),
("v12_s4_bip.wav",4,0),("v13_s4_mira.wav",4,7_000),("v14_s4_mira.wav",4,16_000),("v15_s4_tim.wav",4,24_000),("v16_s4_bip.wav",4,32_000),
("v17_s5_mira.wav",5,0),("v18_s5_mira.wav",5,9_000),("v19_s5_tim.wav",5,18_000),("v20_s5_mira.wav",5,31_000),
("v21_s6_tim.wav",6,0),("v22_s6_bip.wav",6,8_000),("v23_s6_mira.wav",6,13_000),("v24_s6_tim.wav",6,17_000),("v25_s6_mira.wav",6,24_000),
("v26_s7_tim.wav",7,0),("v27_s7_mira.wav",7,11_000),
("v28_s8_mira.wav",8,0),("v29_s8_tim.wav",8,9_000),("v30_s8_bip.wav",8,14_000),
]

def silence():
    return AudioSegment.silent(duration=DURATION_MS, frame_rate=48000).set_channels(2)

dialogue, effects, music = silence(), silence(), silence()
cue_log = []
assert len(CUES) == 30 and len({name for name, _, _ in CUES}) == 30, "EP002 must contain exactly 30 unique dialogue cues"
previous_end = 0
for filename, scene, offset in sorted(CUES, key=lambda item: SCENES[item[1]][0] + item[2]):
    source = EP / filename
    if not source.is_file():
        raise FileNotFoundError(f"Required dialogue source missing: {source}")
    audio = AudioSegment.from_wav(source).set_frame_rate(48000).set_channels(2)
    start = SCENES[scene][0] + offset
    if start < previous_end:
        raise ValueError(f"{filename} overlaps the previous dialogue cue by {previous_end-start} ms")
    if start + len(audio) > SCENES[scene][1]:
        raise ValueError(f"{filename} exceeds scene {scene} window")
    previous_end = start + len(audio)
    dialogue = dialogue.overlay(audio, position=start)
    cue_log.append({"file": filename, "scene": scene, "start_ms": start, "duration_ms": len(audio)})

# Quiet, continuous shaded-day ambience only under scene 3.
bed = AudioSegment.from_wav(EP / "bed_canopy_shade_v1.wav").set_frame_rate(48000).set_channels(2) - 24
bed = bed.fade_in(500).fade_out(500)
for pos in range(SCENES[3][0], SCENES[3][1], len(bed)):
    effects = effects.overlay(bed[:min(len(bed), SCENES[3][1]-pos)], position=pos)

click = AudioSegment.from_wav(EP / "sfx_flashlight_click_v1.wav").set_frame_rate(48000).set_channels(2) - 12
click = click.fade_in(5).fade_out(30)
effects = effects.overlay(click, position=SCENES[3][0] + 10_000)
# Reuse approved EP001 one-shot motifs: soft bubble pop and Beep blips.
legacy = ROOT / "ep001"
plup = AudioSegment.from_wav(legacy / "sfx_plup_v1.wav").set_frame_rate(48000).set_channels(2) - 10
plup = plup.fade_in(5).fade_out(40)
blip = AudioSegment.from_wav(legacy / "sfx_blip_bip_v1.wav").set_frame_rate(48000).set_channels(2) - 14
blip = blip.fade_in(5).fade_out(30)
effects = effects.overlay(plup, position=12_000)
effects = effects.overlay(blip, position=29_000)
effects = effects.overlay(blip, position=226_000)
shimmer = AudioSegment.from_wav(EP / "sfx_gliss_shimmer_v1.wav").set_frame_rate(48000).set_channels(2) - 23
shimmer = shimmer.fade_in(100).fade_out(250)
for pos in (2_000, 92_000, 132_000):
    effects = effects.overlay(shimmer[:min(len(shimmer), DURATION_MS-pos)], position=pos)

jingle = AudioSegment.from_wav(ROOT / "system/jingle_apochemu_v1.wav").set_frame_rate(48000).set_channels(2) - 8
music = music.overlay(jingle[:15_000], position=230_000)
music = music.overlay(jingle[:15_000], position=245_000)

# Conservative dialogue-forward balance; no aggressive loudness maximization.
dialogue = compress_dynamic_range(dialogue, threshold=-22.0, ratio=2.0, attack=8, release=120)
master = dialogue.overlay(effects).overlay(music)
master = normalize(master, headroom=1.5)
OUT.mkdir(parents=True, exist_ok=True)
dialogue.export(OUT/"dialogue_stem.wav", format="wav")
effects.export(OUT/"effects_stem.wav", format="wav")
music.export(OUT/"music_stem.wav", format="wav")
master.export(OUT/"EP002_audio_assembly_rough_v01.wav", format="wav")
(OUT/"assembly_manifest.json").write_text(json.dumps({
    "episode":"GEN-APO-002","runtime_ms":len(master),"sample_rate":48000,"channels":2,
    "dialogue_cues":cue_log,"cue_count":len(cue_log),
    "mix_status":"ROUGH_ASSEMBLY_REQUIRES_HUMAN_LISTEN_AND_MIX_REVIEW",
    "gates_changed":False
},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
assert len(cue_log)==30 and len(master)==DURATION_MS
print(f"PASS: assembled {len(cue_log)}/30 cues; {len(master)/1000:.1f}s; 48kHz stereo")
