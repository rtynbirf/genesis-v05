#!/usr/bin/env python3
"""Render EP002 S01_SH02 as a keyframed 2D cut-out character performance.

Uses the committed storyboard layout as source artwork, separates the existing
character into head/body/arm groups, and animates the arm, body, head and bubble.
This is a deterministic production render, not a pan/zoom slideshow.
"""
from __future__ import annotations
import argparse, json, math, shutil, subprocess, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg

ROOT = Path(__file__).resolve().parents[1]
SVG = ROOT / "assets/visual/ep002/S01_SH02_tim_reaches_color.svg"
AUDIO = ROOT / "assets/audio/ep002/v02_s1_mira.wav"
FPS, WIDTH, HEIGHT, DURATION = 24, 1280, 720, 6.0
NS = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", "http://www.w3.org/2000/svg")

def run(args):
    subprocess.run([str(x) for x in args], check=True)

def ease(a, b, t):
    t = max(0.0, min(1.0, (t-a)/(b-a)))
    return t*t*(3-2*t)

def interpolate(t, keys):
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            return va + (vb-va)*ease(ta, tb, t)
    return keys[0][1] if t < keys[0][0] else keys[-1][1]

def build_rig():
    tree = ET.parse(SVG)
    root = tree.getroot()
    nodes = list(root)
    # The source layout's iridescent bubble is a circle plus three highlight bands.
    bubble = ET.Element(NS+"g", {"id":"bubble_rig"})
    for node in nodes[2:6]:
        root.remove(node)
        bubble.append(node)
    root.insert(2, bubble)
    # Tim is a cut-out puppet: separate head, torso and the two arm/hand shapes.
    tim = next(n for n in root if n.tag == NS+"g" and n.get("transform") == "translate(365 370)")
    parts = list(tim)
    head = ET.Element(NS+"g", {"id":"tim_head_rig"})
    for node in parts[:5]:
        tim.remove(node); head.append(node)
    arm = ET.Element(NS+"g", {"id":"tim_reaching_arm_rig"})
    for node in list(tim)[-2:]:
        tim.remove(node); arm.append(node)
    tim.insert(0, head)
    tim.append(arm)
    tim.set("id", "tim_body_rig")
    return tree, bubble, tim, head, arm

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    args=ap.parse_args()
    for tool in ("ffmpeg","ffprobe"):
        if not shutil.which(tool): raise SystemExit(f"Missing {tool}")
    if not SVG.is_file() or not AUDIO.is_file(): raise SystemExit("Missing approved EP002 shot source SVG or dialogue WAV")
    tree,bubble,tim,head,arm=build_rig()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td); frames=tmp/"frames"; frames.mkdir()
        for frame in range(round(FPS*DURATION)):
            t=frame/FPS
            # Tim notices the moving iridescent patch, leans in, reaches, misses,
            # then reacts. The bubble responds to the near-contact and floats away.
            body_x=interpolate(t,[(0,0),(1.2,0),(3.1,50),(4.1,50),(5.4,32),(5.96,32)])
            arm_scale=interpolate(t,[(0,1.0),(1.6,1.0),(2.8,1.18),(3.65,1.65),(4.0,1.65),(4.8,1.0),(5.96,1.0)])
            arm_angle=interpolate(t,[(0,0),(2.6,0),(3.65,10),(4.0,10),(4.8,-7),(5.96,-7)])
            head_angle=interpolate(t,[(0,0),(2.5,0),(3.5,-5),(4.25,-5),(5.2,3),(5.96,3)])
            bubble_x=interpolate(t,[(0,0),(3.4,0),(3.85,18),(4.5,42),(5.96,55)])
            bubble_y=interpolate(t,[(0,0),(3.4,0),(4.0,-12),(4.7,-26),(5.96,-18)])
            tim.set("transform",f"translate({body_x:.3f} 0)")
            head.set("transform",f"rotate({head_angle:.3f} 0 0)")
            arm.set("transform",f"translate(80 145) rotate({arm_angle:.3f}) scale({arm_scale:.4f} 1) translate(-80 -145)")
            bubble.set("transform",f"translate({bubble_x:.3f} {bubble_y:.3f})")
            # Soft contact ripple, never a flash/strobe.
            old=[n for n in root if n.get("id")=="contact_ripple"]
            for n in old: root.remove(n)
            strength=ease(3.55,3.95,t)*(1-ease(4.25,4.8,t))
            if strength>0.005:
                ripple=ET.Element(NS+"circle",{"id":"contact_ripple","cx":"790","cy":"300",
                    "r":f"{18+strength*24:.2f}","fill":"none","stroke":"#fff7c8",
                    "stroke-width":f"{2+strength*3:.2f}","opacity":f"{strength*.7:.3f}"})
                root.append(ripple)
            svg=ET.tostring(root,encoding="utf-8",xml_declaration=True)
            cairosvg.svg2png(bytestring=svg,write_to=str(frames/f"frame_{frame:04d}.png"),
                             output_width=WIDTH,output_height=HEIGHT)
        silent=tmp/"silent.mp4"
        run(["ffmpeg","-y","-framerate",FPS,"-i",frames/"frame_%04d.png",
             "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",
             "-t",DURATION,silent])
        run(["ffmpeg","-y","-i",silent,"-i",AUDIO,"-map","0:v:0","-map","1:a:0",
             "-t",DURATION,"-c:v","copy","-c:a","aac","-b:a","192k",
             "-movflags","+faststart",args.output])
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate",
        "-of","json",str(args.output)],text=True))
    video=next(s for s in probe["streams"] if s["codec_type"]=="video")
    audio=next(s for s in probe["streams"] if s["codec_type"]=="audio")
    duration=float(probe["format"]["duration"])
    assert video["width"]==WIDTH and video["height"]==HEIGHT
    assert video["r_frame_rate"]=="24/1" and audio["codec_name"]=="aac"
    assert abs(duration-DURATION)<=0.08
    report={"episode":"EP002","shot":"002-01-02","status":"BUILT_QC_PASS",
      "animation_method":"keyframed_2d_cutout_rig","animated_channels":["tim_body_translation",
      "head_rotation","reaching_arm_rotation_and_scale","bubble_translation","contact_ripple"],
      "interaction":"Tim reaches toward the iridescent patch; bubble recoils and floats away",
      "duration_sec":duration,"resolution":f"{WIDTH}x{HEIGHT}","fps":FPS,
      "video_codec":video["codec_name"],"audio_codec":audio["codec_name"],
      "source_art":str(SVG.relative_to(ROOT)),"dialogue":str(AUDIO.relative_to(ROOT)),
      "ffprobe":"PASS","creative_review":"PENDING"}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
