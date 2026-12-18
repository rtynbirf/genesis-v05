#!/usr/bin/env python3
"""Generate a deterministic, engine-neutral 2D animation blueprint for EP002.

This creates a production contract (skeleton, pivots, facial poses, walk cycle,
blink timing, phoneme map and shot requirements), not fabricated character art.
Layered source artwork remains a hard prerequisite for executable rigging.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
from build_character_rig_readiness import ROOT, BASE, CHARACTERS, REQUIRED_LAYERS, RIG_SOURCE

OUT = BASE / "assets/animation"
BONES = [
 {"name":"root","parent":None,"pivot":[0.50,0.50],"limits_deg":[-180,180]},
 {"name":"torso","parent":"root","pivot":[0.50,0.55],"limits_deg":[-12,12]},
 {"name":"head","parent":"torso","pivot":[0.50,0.85],"limits_deg":[-25,25]},
 {"name":"arm_L","parent":"torso","pivot":[0.18,0.20],"limits_deg":[-100,100]},
 {"name":"arm_R","parent":"torso","pivot":[0.82,0.20],"limits_deg":[-100,100]},
 {"name":"leg_L","parent":"root","pivot":[0.38,0.08],"limits_deg":[-45,45]},
 {"name":"leg_R","parent":"root","pivot":[0.62,0.08],"limits_deg":[-45,45]},
]
PHONEMES = {
 "rest":{"jaw_open":0.0,"lip_round":0.0,"lip_wide":0.0},
 "AI":{"jaw_open":0.85,"lip_round":0.0,"lip_wide":0.7},
 "E":{"jaw_open":0.35,"lip_round":0.0,"lip_wide":0.8},
 "O":{"jaw_open":0.35,"lip_round":0.9,"lip_wide":0.0},
 "U":{"jaw_open":0.2,"lip_round":1.0,"lip_wide":0.0},
 "M_B_P":{"jaw_open":0.0,"lip_round":0.0,"lip_wide":0.0},
 "F_V":{"jaw_open":0.15,"lip_round":0.0,"lip_wide":0.2},
 "L":{"jaw_open":0.25,"lip_round":0.0,"lip_wide":0.2},
 "S_Z":{"jaw_open":0.12,"lip_round":0.0,"lip_wide":0.25},
}
def build():
 OUT.mkdir(parents=True,exist_ok=True)
 characters=[]
 for name in CHARACTERS:
  folder=RIG_SOURCE/name
  layers={x:(folder/f"{x}.png").is_file() for x in REQUIRED_LAYERS}
  missing=[x for x,v in layers.items() if not v]
  characters.append({
   "character_id":name,
   "skeleton":{"coordinate_space":"normalized_0_to_1","bones":BONES},
   "facial_controls":{"phoneme_shapes":PHONEMES,"blink":{"closed_duration_ms":110,"interval_ms":[2800,5200],"randomized":True}},
   "animation_clips":{
    "idle":{"duration_frames":96,"fps":24,"loop":True,"tracks":["torso_breath","head_micro_motion","blink"]},
    "walk":{"duration_frames":24,"fps":24,"loop":True,"tracks":["root_bob","leg_L_rotation","leg_R_rotation","arm_L_rotation","arm_R_rotation"],"phase_offset_frames":12},
    "gesture_reach":{"duration_frames":36,"fps":24,"loop":False,"tracks":["torso","head","arm_R"]},
   },
   "source_layers":{"available":[x for x,v in layers.items() if v],"missing":missing},
   "status":"READY_FOR_ENGINE_IMPORT" if not missing else "BLUEPRINT_ONLY_AWAITING_LAYERED_ART",
  })
 report={
  "schema_version":"1.0.0","pipeline":"GENESIS_EP002_2D_CHARACTER_ANIMATION",
  "fps":24,"render_fps":25,"units":"normalized_pivots_and_degrees",
  "interpolation":"cubic_bezier_ease_in_out","motion_policy":{"avoid_unmotivated_motion":True,"avoid_strobing":True,"hold_for_dialogue":True},
  "lip_sync":{"source":"approved_dialogue_wav","alignment":"forced_alignment_required","phoneme_set":list(PHONEMES),"fallback":"jaw_open_from_energy_envelope"},
  "shot_requirements":[
   {"scene":1,"character":"tim","action":"reach_and_recoil","clip":"gesture_reach"},
   {"scene":2,"character":"beep","action":"scan_bubble","clip":"idle"},
   {"scene":3,"character":"tim","action":"flashlight_reaction","clip":"gesture_reach"},
   {"scene":4,"character":"beep","action":"explain_interference_diagram","clip":"idle"},
   {"scene":5,"character":"tim","action":"follow_moving_colour","clip":"gesture_reach"},
   {"scene":6,"character":"tim","action":"look_up_at_sky","clip":"idle"},
   {"scene":7,"character":"tim","action":"turn_to_second_viewpoint","clip":"walk"},
   {"scene":8,"character":"all","action":"final_group_pose","clip":"idle"}
  ],
  "characters":characters,
  "gate":"No engine-ready rig is claimed until required transparent cutout layers exist."
 }
 target=OUT/"ep002_character_animation_blueprint.json"
 target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 return report
def main():
 p=argparse.ArgumentParser();p.add_argument("--strict",action="store_true");a=p.parse_args()
 r=build();blocked=[x["character_id"] for x in r["characters"] if x["status"]!="READY_FOR_ENGINE_IMPORT"]
 print(json.dumps({"status":"READY" if not blocked else "BLUEPRINT_ONLY","characters":len(r["characters"]),"blocked":blocked,"output":str((OUT/"ep002_character_animation_blueprint.json").relative_to(ROOT))}))
 if a.strict and blocked: raise SystemExit(2)
if __name__=="__main__":main()
