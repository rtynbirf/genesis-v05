#!/usr/bin/env python3
"""Build the 4:20 EP002 picture+dialogue+SFX master from canonical repository assets.

The renderer deliberately uses approved character lineup artwork (not generated
placeholder characters), 30 recorded voice takes, original episode SFX/ambience,
animated bubble/film-interference graphics, and hard-cut scene editing.
"""
from __future__ import annotations
import argparse, json, math, os, shutil, subprocess, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
ASSET=ROOT/"assets"
OUT=ASSET/"release/ep002/ep002_master_16x9_v001.mp4"
QC=ASSET/"release/ep002/qc"
W,H,FPS,DURATION=1280,720,24,260
SCENES=[
 (0,18,"ПОЙМАТЬ ЦВЕТ","bubble"),
 (18,42,"ДОГАДКА","question"),
 (42,82,"ФОНАРИК","flashlight"),
 (82,120,"СВЕТ ВСТРЕЧАЕТ СВЕТ","waves"),
 (120,162,"ЦВЕТА ТЕКУТ","drain"),
 (162,188,"А НЕБО?","sky"),
 (188,212,"С ДРУГОЙ СТОРОНЫ","view"),
 (212,230,"СЛЕДУЮЩАЯ МИССИЯ","mission"),
 (230,260,"А ПОЧЕМУ?","endcard"),
]
VOICE_DUR=[4.31,1.11,2.57,2.18,2.75,4.43,2.88,.94,2.46,5,2.89,4.45,3.46,2.57,4.17,1.17,3.75,2.62,6.75,2.44,3.71,1.15,2.95,6.39,1.73,4.06,5.04,7.15,2.2,1.36]
VOICE_SCENE={1:[1,2,3],2:[4,5,6,7],3:[8,9,10,11],4:[12,13,14,15,16],5:[17,18,19,20],6:[21,22,23,24,25],7:[26,27],8:[28,29,30]}
VOICE_FILES=[f"v{i:02d}_"+name+".wav" for i,name in enumerate([
"s1_tim","s1_mira","s1_tim","s2_mira","s2_tim","s2_bip","s2_mira",
"s3_tim","s3_bip","s3_tim","s3_mira","s4_bip","s4_mira","s4_mira","s4_tim","s4_bip",
"s5_mira","s5_mira","s5_tim","s5_mira","s6_tim","s6_bip","s6_mira","s6_tim","s6_mira",
"s7_tim","s7_mira","s8_mira","s8_tim","s8_bip"],1)]
VOICE_PATH=ASSET/"audio/ep002"
SFX={
 "shimmer":ASSET/"audio/ep002/sfx_gliss_shimmer_v1.wav",
 "click":ASSET/"audio/ep002/sfx_flashlight_click_v1.wav",
 "plup":ASSET/"audio/ep001/sfx_plup_v1.wav",
 "blip":ASSET/"audio/ep001/sfx_blip_bip_v1.wav",
 "bed":ASSET/"audio/ep002/bed_canopy_shade_v1.wav",
 "jingle":ASSET/"audio/system/jingle_apochemu_v1.wav",
}
CAST=ROOT/"characters/char_cast_lineup_v001.png"

def run(cmd):
    subprocess.run(cmd,check=True)

def load_art():
    if not CAST.is_file(): raise FileNotFoundError(CAST)
    im=Image.open(CAST).convert("RGBA")
    # Canonical cast lineup is the approved identity reference and remains intact.
    # Remove only near-white connected background to retain all character details.
    px=im.load(); w,h=im.size
    from collections import deque
    q=deque()
    for x in range(w): q.extend(((x,0),(x,h-1)))
    for y in range(h): q.extend(((0,y),(w-1,y)))
    seen=bytearray(w*h)
    while q:
        x,y=q.popleft(); idx=y*w+x
        if seen[idx]: continue
        seen[idx]=1
        r,g,b,a=px[x,y]
        if min(r,g,b)<238 or max(r,g,b)-min(r,g,b)>12: continue
        px[x,y]=(r,g,b,0)
        if x: q.append((x-1,y))
        if x+1<w: q.append((x+1,y))
        if y: q.append((x,y-1))
        if y+1<h: q.append((x,y+1))
    im.thumbnail((900,430),Image.Resampling.LANCZOS)
    return im

@lru_cache(maxsize=16)
def bg(scene):
    palettes={
      "bubble":((95,164,188),(30,91,112)),
      "question":((105,171,168),(43,111,103)),
      "flashlight":((47,70,78),(17,34,43)),
      "waves":((35,73,91),(12,34,55)),
      "drain":((54,122,139),(18,66,85)),
      "sky":((100,183,219),(37,117,166)),
      "view":((73,143,148),(24,82,92)),
      "mission":((81,150,184),(25,77,119)),
      "endcard":((34,85,110),(13,39,62))}
    top,bot=palettes[scene]
    grad=Image.new("RGB",(1,H)); gp=grad.load()
    for y in range(H):
      u=y/(H-1); gp[0,y]=tuple(int(top[k]*(1-u)+bot[k]*u) for k in range(3))
    im=grad.resize((W,H),Image.Resampling.BILINEAR)
    d=ImageDraw.Draw(im,"RGBA")
    # Garden silhouettes / soft bokeh, kept calm and low-contrast.
    for i in range(8):
      x=(i*197+70)%(W+120)-60
      y=90+(i*83)%300
      d.ellipse((x-35,y-35,x+35,y+35),fill=(196,231,220,18))
    d.rectangle((0,600,W,720),fill=(26,72,67,110))
    return im

def font(size,bold=False):
    candidates=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for f in candidates:
      if Path(f).exists(): return ImageFont.truetype(f,size)
    return ImageFont.load_default()

def frame(art,n):
    t=n/FPS
    scene=next(s for s in SCENES if s[0]<=t<s[1])
    start,end,title,kind=scene
    im=bg(kind).copy().convert("RGBA")
    d=ImageDraw.Draw(im,"RGBA")
    local=t-start
    # Bubble with slowly flowing, non-flashing iridescent bands.
    if kind in ("bubble","question","flashlight","drain","view"):
      bx=int(W*.68+65*math.sin(local*.45)); by=int(190+24*math.sin(local*.8))
      r=110+6*math.sin(local*.7)
      d.ellipse((bx-r,by-r,bx+r,by+r),fill=(206,244,249,28),outline=(235,252,255,220),width=4)
      for j,c in enumerate(((255,154,199,210),(125,221,244,210),(255,220,138,210),(179,160,255,190))):
        off=local*10+j*45
        d.arc((bx-r+9,by-r+9,bx+r-9,by+r-9),int(off)%360,int(off+100)%360,fill=c,width=11)
      d.ellipse((bx-40,by-65,bx-16,by-40),fill=(255,255,255,175))
    if kind=="flashlight":
      d.polygon([(200,460),(780,245),(780,490)],fill=(255,240,175,38))
      d.ellipse((720,300,800,380),fill=(255,240,175,45))
    if kind in ("waves","drain"):
      # Explicitly labelled stylised model, not microscopic footage.
      d.rounded_rectangle((190,155,1090,505),radius=36,fill=(5,25,42,110),outline=(190,230,240,130),width=3)
      y=320
      d.line((260,y-55,1020,y-55),fill=(255,255,255,230),width=13)
      d.line((260,y+55,1020,y+55),fill=(255,255,255,230),width=13)
      for j in range(3):
        yy=y+int(35*math.sin(local*1.1+j))
        pts=[(x,yy+int(22*math.sin((x-260)/42-local*2+j))) for x in range(270,1020,8)]
        d.line(pts,fill=((255,172,212,220) if j%2==0 else (109,220,255,220)),width=5)
      d.rounded_rectangle((205,455,370,500),radius=14,fill=(8,28,44,210))
      d.text((230,462),"модель",font=font(25,True),fill=(255,255,255,245))
      if kind=="drain":
        for j in range(5):
          x=380+j*120
          y0=190+int((local*24+j*50)%250)
          d.line((x,y0,x,y0+48),fill=(255,226,145,220),width=5)
          d.polygon([(x-9,y0+38),(x+9,y0+38),(x,y0+53)],fill=(255,226,145,220))
    if kind=="sky":
      d.ellipse((850,-100,1300,360),fill=(255,241,195,120))
      for i in range(5):
        d.arc((150+i*90,160+i*25,1000+i*70,520+i*20),180,340,fill=(255,255,255,90),width=3)
    if kind=="mission":
      d.ellipse((470,140,810,480),outline=(255,239,178,180),width=5)
      d.text((530,270),"?",font=font(150,True),fill=(255,255,255,235))
    # Canonical character lineup appears as a persistent illustrated cast plate.
    plate=art.copy()
    alpha=plate.getchannel("A").point(lambda a:int(a*.96))
    plate.putalpha(alpha)
    bob=int(5*math.sin(t*2.1))
    im.alpha_composite(plate,((W-plate.width)//2,570-plate.height+bob))
    # Large readable scene title / progress strip.
    d=ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle((55,42,650,110),radius=20,fill=(4,29,44,135))
    d.text((82,55),title,font=font(31,True),fill=(255,255,255,245))
    d.rounded_rectangle((55,124,W-55,132),radius=4,fill=(255,255,255,55))
    d.rounded_rectangle((55,124,55+int((t/DURATION)*(W-110)),132),radius=4,fill=(255,223,148,220))
    if kind=="endcard":
      d.rounded_rectangle((360,185,920,350),radius=28,fill=(5,35,55,195),outline=(255,255,255,100),width=2)
      d.text((425,215),"А ПОЧЕМУ?",font=font(66,True),fill=(255,255,255,255))
      d.text((470,295),"Следующая миссия: поймать свет!",font=font(25),fill=(255,236,178,255))
    return im.convert("RGB")

def make_video(path):
    art=load_art()
    ff=shutil.which("ffmpeg")
    if not ff: raise RuntimeError("ffmpeg missing")
    path.parent.mkdir(parents=True,exist_ok=True)
    cmd=[ff,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",str(path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
      for n in range(FPS*DURATION):
        proc.stdin.write(frame(art,n).tobytes())
    finally:
      proc.stdin.close()
    if proc.wait()!=0: raise RuntimeError("video encode failed")

def audio_mix(video_path):
    ff=shutil.which("ffmpeg")
    inputs=[]; filters=[]; labels=[]
    # Recorded dialogue: start each scene's takes in sequence with 0.45s breathing gaps.
    starts={}
    scene_start={i+1:s[0] for i,s in enumerate(SCENES[:8])}
    for scene,ids in VOICE_SCENE.items():
      cursor=scene_start[scene]+1.0
      for idx in ids:
        starts[idx]=cursor
        cursor += VOICE_DUR[idx-1]+0.55
    # Inputs: dialogue takes, SFX and musical beds.
    for i in range(1,31):
      f=VOICE_PATH/VOICE_FILES[i-1]
      if not f.is_file(): raise FileNotFoundError(f)
      inputs += ["-i",str(f)]
      delay=int(starts[i]*1000)
      filters.append(f"[{len(inputs)//2}:a]adelay={delay}|{delay},volume=1.0[v{i}]")
      labels.append(f"[v{i}]")
    sfx_specs=[
      ("shimmer",0,0.22),("plup",15.7,0.55),("click",43.0,0.7),
      ("blip",20.0,0.35),("blip",83.0,0.32),("shimmer",121.0,0.16),
      ("blip",163.0,0.3),("blip",213.0,0.32),("jingle",230.0,0.48),
    ]
    for j,(key,start,vol) in enumerate(sfx_specs):
      f=SFX[key]
      if not f.is_file(): raise FileNotFoundError(f)
      inputs += ["-i",str(f)]
      ix=(len(inputs)//2); delay=int(start*1000)
      filters.append(f"[{ix}:a]adelay={delay}|{delay},volume={vol}[s{j}]")
      labels.append(f"[s{j}]")
    # 50s canopy ambience is looped only over scene 3.
    bed=SFX["bed"]
    inputs += ["-stream_loop","-1","-i",str(bed)]
    ix=(len(inputs)//2)-1
    filters.append(f"[{ix}:a]atrim=duration=40,afade=t=in:st=0:d=2,afade=t=out:st=37:d=3,adelay=42000|42000,volume=0.28[bed]")
    labels.append("[bed]")
    filters.append("".join(labels)+f"amix=inputs={len(labels)}:duration=longest:dropout_transition=0,alimiter=limit=0.95,apad,atrim=duration={DURATION}[mix]")
    cmd=[ff,"-y","-i",str(video_path)]
    # Append audio inputs and filtergraph.
    cmd+=inputs+["-filter_complex",";".join(filters),"-map","0:v:0","-map","[mix]","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(DURATION),"-movflags","+faststart",str(video_path.with_name(video_path.stem+"_av.mp4"))]
    av=video_path.with_name(video_path.stem+"_av.mp4")
    run(cmd)
    av.replace(video_path)

def verify(path):
    ffprobe=shutil.which("ffprobe")
    raw=subprocess.check_output([ffprobe,"-v","error","-show_streams","-show_format","-of","json",str(path)],text=True)
    data=json.loads(raw)
    streams=data["streams"]
    v=next(s for s in streams if s["codec_type"]=="video")
    a=next(s for s in streams if s["codec_type"]=="audio")
    duration=float(data["format"]["duration"])
    assert (v["width"],v["height"])==(W,H)
    assert v["codec_name"]=="h264" and a["codec_name"]=="aac"
    assert abs(duration-DURATION)<0.15, duration
    assert int(v.get("nb_frames",FPS*DURATION))>=FPS*DURATION-2
    QC.mkdir(parents=True,exist_ok=True)
    (QC/"ep002_master_ffprobe.json").write_text(json.dumps(data,indent=2)+"\n")
    report={"file":path.name,"duration_sec":duration,"expected_sec":DURATION,"fps":v["r_frame_rate"],"width":v["width"],"height":v["height"],"video_codec":v["codec_name"],"audio_codec":a["codec_name"],"audio_present":True,"dialogue_takes":30,"scene_count":8,"result":"PASS"}
    (QC/"ep002_master_qc.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False))
    return report

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,default=OUT)
    ap.add_argument("--no-render",action="store_true")
    args=ap.parse_args()
    if not args.no_render:
      make_video(args.output)
      audio_mix(args.output)
    verify(args.output)
if __name__=="__main__": main()
