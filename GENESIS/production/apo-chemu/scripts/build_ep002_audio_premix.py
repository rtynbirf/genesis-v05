#!/usr/bin/env python3
"""Build a 260 s EP002 audio premix from the checked-in source WAV assets."""
from pathlib import Path
import subprocess

ROOT = Path("GENESIS/production/apo-chemu/assets/audio")
OUT = Path("dist/EP002_audio_premix_v01.wav")
OUT.parent.mkdir(parents=True, exist_ok=True)
DUR = 260.0
# Scene starts in the approved EP002 animatic EDL; dialogue order is cue-sheet order.
SCENES = [(0,18),(18,42),(42,82),(82,120),(120,162),(162,188),(188,212),(212,230)]
VOICE_DUR = [4.31,1.11,2.57,2.18,2.75,4.43,2.88,.94,2.46,5.00,2.89,4.45,3.46,2.57,4.17,1.17,3.75,2.62,6.75,2.44,3.71,1.15,2.95,6.39,1.73,4.06,5.04,7.15,2.20,1.36]
files=[]
for i in range(1,31):
    p=next((ROOT/"ep002").glob(f"v{i:02d}_*.wav"))
    files.append(p)
inputs=[]
for p in files: inputs += ["-i",str(p)]
# Ambient bed + shimmer + click + plup/blip + series jingle.
extras=[
 ROOT/"ep002/bed_canopy_shade_v1.wav",
 ROOT/"ep002/sfx_gliss_shimmer_v1.wav",
 ROOT/"ep002/sfx_flashlight_click_v1.wav",
 ROOT/"ep001/sfx_plup_v1.wav",
 ROOT/"ep001/sfx_blip_bip_v1.wav",
 ROOT/"system/jingle_apochemu_v1.wav",
]
for p in extras: inputs += ["-i",str(p)]
filters=[]
voice_labels=[]
for i,(p,d) in enumerate(zip(files,VOICE_DUR)):
    scene=(1 if i<3 else 2 if i<7 else 3 if i<11 else 4 if i<16 else 5 if i<20 else 6 if i<25 else 7 if i<27 else 8)
    a,b=SCENES[scene-1]
    group=[k for k in range(30) if ((k<3 and scene==1) or (3<=k<7 and scene==2) or (7<=k<11 and scene==3) or (11<=k<16 and scene==4) or (16<=k<20 and scene==5) or (20<=k<25 and scene==6) or (25<=k<27 and scene==7) or (27<=k<30 and scene==8))]
    rank=group.index(i)
    total=sum(VOICE_DUR[k] for k in group)+0.45*(len(group)-1)
    available=b-a
    start=a+max(0,(available-total)/2)
    for k in group[:rank]: start += VOICE_DUR[k]+0.45
    ms=round(start*1000)
    filters.append(f"[{i}:a]aresample=48000,adelay={ms}|{ms},volume=1.0[v{i}]")
    voice_labels.append(f"[v{i}]")
# Bed only under shaded flashlight demo (scene 3), gently looped and ducked.
bed_idx=30
filters.append(f"[{bed_idx}:a]aresample=48000,atrim=0:40,volume=0.16,adelay=42000|42000[bed]")
# Shimmer accents at scene 1, 4, 5 and 8, low level.
shim_idx=31
for n,t in enumerate((5,94,126,218)):
    filters.append(f"[{shim_idx}:a]aresample=48000,atrim=0:8,volume=0.18,adelay={t*1000}|{t*1000}[sh{n}]")
# Soft click at the flashlight demonstration; small plup and Beep blips.
click_idx,plup_idx,blip_idx,jingle_idx=32,33,34,35
for lab,idx,t,vol in (("click",click_idx,52,0.22),("plup",plup_idx,12,0.18),("blip1",blip_idx,35,0.12),("blip2",blip_idx,88,0.12),("blip3",blip_idx,222,0.12)):
    filters.append(f"[{idx}:a]aresample=48000,volume={vol},adelay={t*1000}|{t*1000}[{lab}]")
# Series ident is reserved for the final 30 seconds.
filters.append(f"[{jingle_idx}:a]aresample=48000,volume=0.34,adelay=230000|230000[jingle]")
mix_inputs="".join(voice_labels)+"[bed][sh0][sh1][sh2][sh3][click][plup][blip1][blip2][blip3][jingle]"
filters.append(f"{mix_inputs}amix=inputs=41:duration=longest:normalize=0,alimiter=limit=0.92,apad,atrim=0:{DUR},asetpts=N/SR/TB[out]")
cmd=["ffmpeg","-y",*inputs,"-filter_complex",";".join(filters),"-map","[out]","-ar","48000","-ac","2","-c:a","pcm_s24le",str(OUT)]
subprocess.run(cmd,check=True)
probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration,size","-of","default=nw=1",str(OUT)],text=True)
print(probe)
