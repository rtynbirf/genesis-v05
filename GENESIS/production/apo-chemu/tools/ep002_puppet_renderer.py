#!/usr/bin/env python3
"""Render a motion-driven 2D puppet sequence from the approved character sheets.

No generated still-frame slideshow: actors are isolated as transparent sprites,
animated every frame with translation, rotation, scale and timed reactions.
"""
from __future__ import annotations
import argparse, math, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"assets/video/ep002/ep002_puppet_animatic_v001.mp4"
SHEETS={
 "tim":ROOT/"characters/tim/tim_model_sheet_v001.png",
 "mira":ROOT/"characters/mira/mira_model_sheet_v001.png",
 "beep":ROOT/"characters/beep/beep_model_sheet_v001.png",
 "pixel":ROOT/"characters/pixel/pixel_model_sheet_v001.png",
 "bublik":ROOT/"characters/bublik/bublik_model_sheet_v001.png",
}
W,H,FPS=960,540,24
DURATION=32

def sprite(path:Path)->Image.Image:
    if not path.is_file(): raise FileNotFoundError(path)
    im=Image.open(path).convert("RGBA")
    # Model-sheet contract: first two panels are full-body front / three-quarter.
    # Crop the front-view panel only; preserve the full character silhouette.
    im=im.crop((0,0,int(im.width*.27),im.height))
    px=im.load(); w,h=im.size
    bg=px[0,0][:3]
    # Flood-fill only connected neutral background; keep similarly coloured costume pixels.
    from collections import deque
    q=deque(); seen=bytearray(w*h)
    for x in range(w):
        q.append((x,0)); q.append((x,h-1))
    for y in range(h):
        q.append((0,y)); q.append((w-1,y))
    while q:
        x,y=q.popleft(); i=y*w+x
        if seen[i]: continue
        seen[i]=1
        r,g,b,a=px[x,y]
        if max(abs(r-bg[0]),abs(g-bg[1]),abs(b-bg[2]))>24: continue
        px[x,y]=(r,g,b,0)
        if x: q.append((x-1,y))
        if x+1<w: q.append((x+1,y))
        if y: q.append((x,y-1))
        if y+1<h: q.append((x,y+1))
    box=im.getbbox()
    if not box: raise ValueError(f"empty sprite after background removal: {path}")
    return im.crop(box)

def background(t:float)->Image.Image:
    im=Image.new("RGB",(W,H)); p=im.load()
    for y in range(H):
        u=y/H; c=(int(118+75*u),int(190+36*u),int(210+12*u))
        for x in range(W): p[x,y]=c
    d=ImageDraw.Draw(im,"RGBA")
    d.ellipse((680,-150,1120,270),fill=(255,226,137,90))
    d.rectangle((0,390,W,H),fill=(100,170,104,255))
    for x in range(-30,W,150):
        d.ellipse((x,330+(x%3)*8,x+110,455),fill=(59,135,83,210))
    # garden workbench / canopy props
    d.rounded_rectangle((290,365,720,425),18,fill=(139,91,54,255))
    d.rectangle((315,420,335,520),fill=(111,72,45,255)); d.rectangle((675,420,695,520),fill=(111,72,45,255))
    return im

def bubble(draw,x,y,r,t):
    draw.ellipse((x-r,y-r,x+r,y+r),fill=(220,250,255,36),outline=(255,255,255,220),width=4)
    draw.arc((x-r+8,y-r+8,x+r-8,y+r-8),205,310,fill=(255,116,205,235),width=6)
    draw.arc((x-r+8,y-r+8,x+r-8,y+r-8),25,125,fill=(91,224,255,235),width=6)
    draw.ellipse((x-r*.42,y-r*.55,x-r*.12,y-r*.25),fill=(255,255,255,190))

def actor_frame(base,im,x,y,height,angle=0,flip=False):
    if flip: im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    scale=height/im.height
    im=im.resize((max(1,int(im.width*scale)),height),Image.Resampling.LANCZOS)
    im=im.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    base.alpha_composite(im,(int(x-im.width/2),int(y-im.height)))

def render(output:Path):
    actors={k:sprite(v) for k,v in SHEETS.items()}
    ff=shutil.which("ffmpeg")
    if not ff: raise RuntimeError("ffmpeg is required")
    output.parent.mkdir(parents=True,exist_ok=True)
    cmd=[ff,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    total=FPS*DURATION
    try:
        for n in range(total):
            t=n/FPS; frame=background(t).convert("RGBA")
            # Four story beats: bubble escapes, chase, near-collision, shared discovery.
            bx=120+700*(.5+.5*math.sin(t*1.35)); by=145+42*math.sin(t*2.1)
            d=ImageDraw.Draw(frame,"RGBA")
            bubble(d,int(bx),int(by),34+5*math.sin(t*3),t)
            # Actor movement is continuous and independently animated each frame.
            if t<8:
                tx=130+90*t; mx=760-55*t
            elif t<17:
                tx=820-58*(t-8); mx=320+42*(t-8)
            elif t<25:
                tx=300+12*math.sin(t*2); mx=660+10*math.sin(t*2.2)
            else:
                tx=360+8*math.sin(t*1.5); mx=560+8*math.sin(t*1.7)
            actor_frame(frame,actors["tim"],tx,405+5*math.sin(t*5),205,angle=5*math.sin(t*4))
            actor_frame(frame,actors["mira"],mx,410+4*math.sin(t*4.5),218,angle=4*math.sin(t*3.2))
            actor_frame(frame,actors["bublik"],(tx+mx)/2+35*math.sin(t*3),432,105,angle=12*math.sin(t*7))
            actor_frame(frame,actors["pixel"],780+10*math.sin(t*1.4),430,100,angle=2*math.sin(t*2))
            actor_frame(frame,actors["beep"],500+38*math.sin(t*2),250+12*math.sin(t*4),100,angle=8*math.sin(t*3))
            d=ImageDraw.Draw(frame,"RGBA")
            # expressive comic punctuation, not lecture cards
            if 7.5<t<9.5 or 16<t<18:
                d.text((bx+38,by-45),"!",fill=(255,255,255,255),stroke_width=2,stroke_fill=(25,90,110,255))
            if t>24:
                d.ellipse((430,95,530,195),outline=(255,240,170,230),width=5)
            proc.stdin.write(frame.convert("RGB").tobytes())
    finally:
        proc.stdin.close()
    code=proc.wait()
    if code: raise RuntimeError(f"ffmpeg exited {code}")
    return total

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,default=OUT)
    args=ap.parse_args()
    frames=render(args.output)
    print(f"RENDERED {args.output} frames={frames} duration={frames/FPS:.2f}s")
if __name__=="__main__": main()
