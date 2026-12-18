#!/usr/bin/env python3
"""Build/check the EP001 shot queue against the canonical 35-shot editorial plan.

The existing renderer remains the rendering authority. This adapter turns the
canonical shotlist into independently renderable, traceable shot tasks.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/"GENESIS/production/apo-chemu"
SHOTLIST=BASE/"PILOT_001_STORYBOARD_SHOTLIST.md"
RENDERER=ROOT/"scripts/gen_ep001_final.py"
FPS=25

def parse():
    rows=[]
    for line in SHOTLIST.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or re.match(r"\|\s*[-: ]+\|",line): continue
        cells=[x.strip() for x in line.strip("|").split("|")]
        if len(cells)<10 or not cells[0].isdigit(): continue
        n=int(cells[0]); tm=re.fullmatch(r"(\d+):(\d{2})–(\d+):(\d{2})",cells[2])
        if not tm: raise ValueError(f"shot {n}: invalid timecode {cells[2]!r}")
        a=int(tm[1])*60+int(tm[2]); b=int(tm[3])*60+int(tm[4])
        rows.append({"shot_id":f"EP001-S{n:02d}","number":n,"scene":int(cells[1]),"start_seconds":a,"end_seconds":b,"duration_frames":(b-a)*FPS,"framing":cells[3],"action":cells[4],"dialogue":cells[5],"sfx":cells[6],"wardrobe":cells[7],"notes":cells[8]})
    return rows

def validate(rows):
    errors=[]
    if len(rows)!=35: errors.append(f"expected 35 shots, got {len(rows)}")
    if [r["number"] for r in rows]!=list(range(1,36)): errors.append("shot numbering must be contiguous 1..35")
    cursor=0
    for r in rows:
        if r["start_seconds"]!=cursor: errors.append(f"{r['shot_id']}: gap/overlap at {cursor}s")
        if r["end_seconds"]<=r["start_seconds"]: errors.append(f"{r['shot_id']}: non-positive duration")
        cursor=r["end_seconds"]
    if cursor!=260: errors.append(f"timeline ends at {cursor}s, expected 260s")
    return errors

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--check",action="store_true")
    ap.add_argument("--render",action="store_true",help="render every shot separately using the canonical renderer")
    ap.add_argument("--out",default="build/ep001/shots")
    args=ap.parse_args()
    rows=parse(); errors=validate(rows)
    if errors:
        print("FAIL EP001 shot queue"); print("\n".join(" - "+x for x in errors)); return 1
    print(f"PASS EP001 shot queue: {len(rows)} shots, {sum(x['duration_frames'] for x in rows)} frames, {rows[-1]['end_seconds']}s")
    if args.check or not args.render: return 0
    out=ROOT/args.out; out.mkdir(parents=True,exist_ok=True)
    for r in rows:
        dest=out/(r["shot_id"]+".mp4")
        cmd=[sys.executable,str(RENDERER),"--render","--from",str(r["start_seconds"]*FPS),"--to",str(r["end_seconds"]*FPS),"--out",str(dest)]
        print("RENDER",r["shot_id"],r["start_seconds"],r["end_seconds"],flush=True)
        subprocess.run(cmd,cwd=ROOT,check=True)
        if not dest.exists() or dest.stat().st_size==0: raise RuntimeError(f"renderer produced no file for {r['shot_id']}")
    (out/"shot_manifest.json").write_text(json.dumps({"episode_id":"GEN-APO-001","fps":FPS,"duration_seconds":260,"shots":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"RENDERED {len(rows)} independent shots to {out}")
    return 0
if __name__=="__main__": raise SystemExit(main())
