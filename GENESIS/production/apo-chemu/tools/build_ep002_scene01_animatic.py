#!/usr/bin/env python3
"""Build a real scene-one EP002 animatic from committed SVG layouts and recorded dialogue."""
from pathlib import Path
import argparse, json, subprocess, sys, tempfile
import cairosvg

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"
OUT_DEFAULT=ROOT/"build/ep002_scene01_animatic_v001.mp4"
SHOTS=[
 ("S01_SH01_bubble_float.svg","v01_s1_tim.wav","wide"),
 ("S01_SH02_tim_reaches_color.svg","v02_s1_mira.wav","push"),
 ("S01_SH03_soft_pop.svg","v03_s1_tim.wav","wide"),
]
def run(cmd):
    subprocess.run([str(x) for x in cmd],check=True)
def probe(path):
    raw=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,codec_name,width,height,r_frame_rate","-of","json",str(path)],text=True)
    return json.loads(raw)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,default=OUT_DEFAULT)
    ap.add_argument("--report",type=Path)
    args=ap.parse_args()
    ffmpeg="ffmpeg"
    for tool in (ffmpeg,"ffprobe"):
        if subprocess.call(["bash","-lc",f"command -v {tool} >/dev/null 2>&1"])!=0:
            raise SystemExit(f"Missing required tool: {tool}")
    audio=ASSETS/"audio/ep002"
    visuals=ASSETS/"visual/ep002"
    out=args.output.resolve(); out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td); clips=[]; durations=[]
        for i,(svg,wav,motion) in enumerate(SHOTS):
            svgp=visuals/svg; wavp=audio/wav
            if not svgp.is_file() or not wavp.is_file():
                raise SystemExit(f"Missing shot input: {svgp} or {wavp}")
            png=tmp/f"shot{i}.png"
            cairosvg.svg2png(url=str(svgp),write_to=str(png),output_width=1280,output_height=720)
            voice_dur=float(probe(wavp)["format"]["duration"])
            if voice_dur<=0 or voice_dur>6: raise SystemExit(f"Dialogue must fit its 6-second shot: {wavp} ({voice_dur:.3f}s)")
            durations.append(voice_dur)
            shot_dur=6.0
            clip=tmp/f"shot{i}.mp4"
            # Every recorded line is kept at its native duration. Subtle camera drift adds life without inventing character motion.
            zoom="min(zoom+0.00035,1.045)" if motion=="push" else "1.015"
            vf=f"scale=1440:810,zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1280x720:fps=24,format=yuv420p"
            run([ffmpeg,"-y","-loop","1","-i",png,"-i",wavp,"-t",f"{shot_dur:.6f}","-vf",vf,"-r","24","-c:v","libx264","-preset","veryfast","-crf","20","-af","apad","-c:a","aac","-b:a","192k",clip])
            clips.append(clip)
        concat=tmp/"concat.txt"
        concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
        joined=tmp/"joined.mp4"
        run([ffmpeg,"-y","-f","concat","-safe","0","-i",concat,"-c","copy",joined])
        # Gentle canopy ambience and original shimmer/pop effects, mixed under the dialogue.
        bed=audio/"bed_canopy_shade_v1.wav"
        shimmer=audio/"sfx_gliss_shimmer_v1.wav"
        pop=audio/"sfx_flashlight_click_v1.wav"
        inputs=["-i",joined]
        for p in (bed,shimmer,pop):
            if p.is_file(): inputs += ["-i",p]
        filters=["[0:a]volume=1.0[dialogue]"]
        labels=[]
        idx=1
        if bed.is_file():
            filters.append(f"[{idx}:a]volume=0.16,aloop=loop=-1:size=2147483647[bed]"); labels.append("[bed]"); idx+=1
        if shimmer.is_file():
            filters.append(f"[{idx}:a]volume=0.20,adelay=250|250[shimmer]"); labels.append("[shimmer]"); idx+=1
        if pop.is_file():
            filters.append(f"[{idx}:a]volume=0.18,adelay={int(sum(durations[:2])*1000)}|{int(sum(durations[:2])*1000)}[pop]"); labels.append("[pop]")
        mix="[dialogue]"+ "".join(labels)+f"amix=inputs={1+len(labels)}:duration=first:dropout_transition=2,alimiter=limit=0.95[mix]"
        filters.append(mix)
        run([ffmpeg,"-y",*inputs,"-filter_complex",";".join(filters),"-map","0:v:0","-map","[mix]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",out])
    meta=probe(out)
    v=next(s for s in meta["streams"] if s.get("codec_type")=="video") if any(s.get("codec_type")=="video" for s in meta["streams"]) else meta["streams"][0]
    duration=float(meta["format"]["duration"])
    report={"episode":"EP002","sequence":"S01","status":"BUILT","output":str(out),"duration_sec":duration,"shot_voice_durations_sec":durations,"shot_hold_sec":6,"planned_scene_duration_sec":18,"shot_hold_sec":6,"planned_scene_duration_sec":18,"resolution":f'{v.get("width")}x{v.get("height")}','frame_rate':v.get("r_frame_rate"),"video_codec":v.get("codec_name"),"audio_codec":next((s.get("codec_name") for s in meta["streams"] if s.get("codec_type")=="audio"),None),"ffprobe":"PASS","inputs":[x[0] for x in SHOTS]+[x[1] for x in SHOTS]}
    if report_path:=args.report:
        report_path.parent.mkdir(parents=True,exist_ok=True); report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
