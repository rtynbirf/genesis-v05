#!/usr/bin/env python3
"""Fail-closed EP002 animatic asset and timeline validator.

Checks the locked storyboard timing and all 30 recorded voice clips. It never
substitutes generated cards, re-times dialogue, or claims a render exists.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

def validate(root: Path, timeline: dict) -> dict:
    errors, missing_audio, missing_visuals = [], [], []
    scenes = timeline["scenes"]
    if len(scenes) != 8:
        errors.append(f"expected 8 scenes, found {len(scenes)}")
    cursor = 0
    seen_shots = set()
    for scene in scenes:
        if scene["start_sec"] != cursor:
            errors.append(f'{scene["id"]}: timeline gap/overlap at {cursor}s')
        if scene["end_sec"] - scene["start_sec"] != scene["duration_sec"]:
            errors.append(f'{scene["id"]}: duration mismatch')
        cursor = scene["end_sec"]
        if len(scene["voice_assets"]) == 0:
            errors.append(f'{scene["id"]}: no voice assets')
        for asset in scene["voice_assets"]:
            if not (root / "assets/audio/ep002" / asset).is_file():
                missing_audio.append(asset)
        for shot in scene["editorial_visual_beats"]:
            if shot in seen_shots:
                errors.append(f"duplicate shot id: {shot}")
            seen_shots.add(shot)
        for rel in scene["required_visual_assets"]:
            if not (root / rel).is_file():
                missing_visuals.append(rel)
    mark = timeline["series_mark"]
    if cursor != timeline["duration"]["core_sec"]:
        errors.append(f"core ends at {cursor}s, expected {timeline['duration']['core_sec']}s")
    if mark["start_sec"] != cursor or mark["end_sec"] - mark["start_sec"] != mark["duration_sec"]:
        errors.append("series mark timing is not contiguous")
    if mark["end_sec"] != timeline["duration"]["total_sec"]:
        errors.append("total duration does not match timeline")
    if not (root / mark["music_asset"]).is_file():
        missing_audio.append(mark["music_asset"])
    for rel in mark["required_visual_assets"]:
        if not (root / rel).is_file():
            missing_visuals.append(rel)
    voice_count = sum(len(s["voice_assets"]) for s in scenes)
    if voice_count != 30:
        errors.append(f"expected 30 voice clips, found {voice_count}")
    return {
        "schema":"genesis-animatic-validation-report",
        "episode_id":timeline["episode_id"],
        "timeline_valid":not errors,
        "audio_ready":not missing_audio,
        "visual_ready":not missing_visuals,
        "render_authorized":not errors and not missing_audio and not missing_visuals,
        "scene_count":len(scenes),"visual_beat_count":len(seen_shots),"voice_clip_count":voice_count,
        "core_duration_sec":timeline["duration"]["core_sec"],
        "total_duration_sec":timeline["duration"]["total_sec"],
        "errors":errors,"missing_audio_assets":sorted(set(missing_audio)),
        "missing_visual_assets":sorted(set(missing_visuals)),
        "decision":"READY_FOR_ANIMATIC_RENDER" if not errors and not missing_audio and not missing_visuals else "BLOCKED_MISSING_APPROVED_MEDIA_OR_INVALID_TIMELINE"
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,required=True,help="GENESIS/production/apo-chemu directory")
    p.add_argument("--timeline",type=Path)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    timeline_path=a.timeline or a.root/"EP002_ANIMATIC_TIMELINE.json"
    result=validate(a.root,json.loads(timeline_path.read_text(encoding="utf-8")))
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("timeline_valid","audio_ready","visual_ready","render_authorized","scene_count","shot_count","voice_clip_count","total_duration_sec","decision")},ensure_ascii=False))
    return 0 if result["timeline_valid"] and result["audio_ready"] else 1  # missing approved visuals are reported blockers, not CI code defects

if __name__=="__main__":
    raise SystemExit(main())
