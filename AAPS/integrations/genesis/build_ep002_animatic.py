#!/usr/bin/env python3
"""Build a reproducible EP002 audio-visual animatic from GENESIS-owned assets.

Requires Python 3.11+, Pillow, and ffmpeg/ffprobe. Produces a 260 s / 25 fps
H.264 MP4, Russian SRT, per-scene keyframes, and machine-readable QC.
This is an editorial animatic, not final character animation or release master.
"""
from __future__ import annotations
import argparse, json, math, os, shutil, subprocess, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "GENESIS/production/apo-chemu"
AUDIO = BASE / "assets/audio/ep002"
MODEL = BASE / "assets/model-sheets"
OUT = BASE / "assets/video/ep002"
FPS, W, H, TOTAL = 25, 1280, 720, 260
SCENES = [
    (18,"ПОЙМАТЬ ЦВЕТ","Тим тянется к цветному пятну — оно плавно перетекает по пузырю."),
    (24,"ДОГАДКА","Гипотеза о радуге внутри пузыря. Бип сканирует плёнку."),
    (40,"ФОНАРИК","Взрослый держит рамку. Свет на плёнке включается и гаснет."),
    (38,"СВЕТ ВСТРЕЧАЕТ СВЕТ","Модель: два отражения на границах тонкой мыльной плёнки."),
    (42,"ЦВЕТА ТЕКУТ","Толщина плёнки меняется; цветные полосы медленно движутся вниз."),
    (26,"А НЕБО?","Пузырь и небо показаны раздельно: причины цвета разные."),
    (24,"С ДРУГОЙ СТОРОНЫ","Наблюдение с двух сторон рамки — только вместе со взрослым."),
    (18,"СЛЕДУЮЩАЯ МИССИЯ","Новый вопрос: почему небо голубое?"),
    (30,"А ПОЧЕМУ? · 002","Серия-марка. Почему мыльный пузырь переливается цветами?"),
]
# Audio order and verbatim screenplay captions, grouped by scene.
CUES = [
("v01_s1_tim.wav","ТИМ","Я же целился точно в цвет! Он был здесь — и уплыл!"),
("v02_s1_mira.wav","МИРА","Уплыл? Или перетёк?"),
("v03_s1_tim.wav","ТИМ","Разве цвет умеет течь?"),
("v04_s2_mira.wav","МИРА","Почему мыльный пузырь переливается цветами?"),
("v05_s2_tim.wav","ТИМ","Я понял! Он блестит, потому что внутри радуга! Она светится сквозь плёнку!"),
("v06_s2_bip.wav","БИП","Проверяю радугу внутри. Сканирую малый пузырь… сканирую свободный пузырь… Радуга внутри не найдена. А цвета на плёнке — есть!"),
("v07_s2_mira.wav","МИРА","Хорошая догадка. Давай проверим: если цвета живут внутри, зачем им наш фонарик? Отнесём рамку в тёмный угол."),
("v08_s3_tim.wav","ТИМ","Раз… два… включаю!"),
("v09_s3_bip.wav","БИП","Фиксирую: свет включён — цвета есть. Свет погашен — цвета почти пропали."),
("v10_s3_tim.wav","ТИМ","Значит, радуга не внутри! Цвета появляются вместе со светом!"),
("v11_s3_mira.wav","МИРА","Точно. Цвет делает сам свет — когда встречается с плёнкой."),
("v12_s4_bip.wav","БИП","Показываю модель! Вот плёнка: наружная сторона и внутренняя. Свет отражается от обеих — и две волны встречаются!"),
("v13_s4_mira.wav","МИРА","Волны встретились вместе — цвет усиливается."),
("v14_s4_mira.wav","МИРА","Встретились не вместе — цвет гаснет. Какие цвета останутся — решает толщина плёнки."),
("v15_s4_tim.wav","ТИМ","То есть свет как будто встречается с самим собой?!"),
("v16_s4_bip.wav","БИП","Подтверждаю: свет назначил встречу сам с собой. Опоздавших нет."),
("v17_s5_mira.wav","МИРА","Плёнка обычно стекает вниз и понемногу испаряется."),
("v18_s5_mira.wav","МИРА","Поэтому её толщина всё время меняется."),
("v19_s5_tim.wav","ТИМ","Понял! Мой цвет не убежал от пальца — он перетёк, потому что плёнка стала другой!"),
("v20_s5_mira.wav","МИРА","Да. И перед самым лопанием плёнка такая тонкая, что места на ней почти прозрачные."),
("v21_s6_tim.wav","ТИМ","Погоди… А небо? Оно голубое… Может, оно тоже плёнка?"),
("v22_s6_bip.wav","БИП","Проверяю толщину неба… Ошибка: небо слишком большое. Расчёт отменён."),
("v23_s6_mira.wav","МИРА","Нет. Небо — не плёнка. И цвет ему даёт совсем другая физика."),
("v24_s6_tim.wav","ТИМ","Значит, похожие цвета — а причины могут быть разные?"),
("v25_s6_mira.wav","МИРА","Точно. Почему небо голубое — это отдельный вопрос. И он уже совсем близко."),
("v26_s7_tim.wav","ТИМ","Попробуй вместе со взрослым: посмотри на плёнку с одной стороны, потом обойди и посмотри с другой."),
("v27_s7_mira.wav","МИРА","Что меняется? А что осталось таким же?"),
("v28_s8_mira.wav","МИРА","В пузырях цвета — от встречи света с самим собой. А что ещё умеет свет?"),
("v29_s8_tim.wav","ТИМ","Например… почему небо голубое?"),
("v30_s8_bip.wav","БИП","Новый вопрос принят! Следующая миссия: поймать свет!"),
]
def run(args):
    subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
def font(size,bold=False):
    candidates=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def wrap(draw,text,f,maxw):
    words=text.split(); lines=[]; cur=""
    for word in words:
        test=(cur+" "+word).strip()
        if draw.textbbox((0,0),test,font=f)[2] <= maxw: cur=test
        else:
            if cur: lines.append(cur)
            cur=word
    if cur: lines.append(cur)
    return lines
SCENE_CAST = {
    1: ("tim", "mira"), 2: ("tim", "mira", "beep"),
    3: ("tim", "mira", "beep"), 4: ("beep", "mira"),
    5: ("tim", "mira"), 6: ("tim", "mira", "beep"),
    7: ("tim", "mira"), 8: ("tim", "mira", "beep"),
    9: ("tim", "mira", "beep"),
}
def add_model_reference(draw, im, index):
    """Show a source-owned model-sheet reference on the editorial board."""
    cast = SCENE_CAST.get(index, ())
    if not cast:
        return
    panel = Image.new("RGB", (350, 190), (18, 38, 55))
    pd = ImageDraw.Draw(panel)
    slot_w = max(1, 330 // len(cast))
    for j, character in enumerate(cast):
        candidates = [
            MODEL / f"MS_{character.upper()}_v1.png",
            BASE / "characters" / character / f"{character}_model_sheet_v001.png",
        ]
        source = next((p for p in candidates if p.is_file()), None)
        if source is None:
            continue
        with Image.open(source) as raw:
            thumb = raw.convert("RGB")
            thumb.thumbnail((slot_w - 8, 145), Image.Resampling.LANCZOS)
            x = 10 + j * slot_w + (slot_w - thumb.width) // 2
            y = 8 + (145 - thumb.height) // 2
            panel.paste(thumb, (x, y))
        pd.text((10 + j * slot_w, 160), character.upper(), font=font(13, True), fill=(150, 225, 235))
    im.paste(panel, (90, 455))
    draw.rounded_rectangle((86, 451, 444, 649), radius=12, outline=(100, 205, 225, 190), width=2)
def make_card(index,scene,out):
    title,desc=scene[1],scene[2]
    im=Image.new("RGB",(W,H),(9,24,39)); px=im.load()
    # Slow, restrained radial colour field; no flashes/strobes.
    for y in range(H):
        for x in range(W):
            t=max(0,1-math.sqrt(((x-900)/900)**2+((y-280)/800)**2))
            px[x,y]=(int(9+15*t),int(24+35*t),int(39+70*t))
    d=ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle((54,48,1226,670),radius=30,fill=(10,25,42,220),outline=(100,205,225,150),width=2)
    d.text((92,82),f"EP002   /   SCENE {index:02d}",font=font(22,True),fill=(115,222,230))
    d.text((92,135),title,font=font(46,True),fill=(255,255,255))
    # Thin-film bubble: layered translucent ellipses, not a fixed colour sequence.
    bx,by=870,390
    d.ellipse((bx-180,by-180,bx+180,by+180),fill=(120,190,220,18),outline=(210,240,255,180),width=4)
    for k,col in enumerate([(115,225,230,65),(235,145,205,55),(255,220,130,55),(130,170,255,55)]):
        inset=18+k*23
        d.arc((bx-160+inset,by-160+inset,bx+160-inset,by+160-inset),start=205+k*18,end=330+k*35,fill=col,width=13)
    d.ellipse((bx-75,by-105,bx-20,by-50),fill=(255,255,255,75))
    # Scene-specific diagram layer.
    if index==4:
        d.line((680,340,1045,340),fill=(130,225,255,220),width=5)
        d.line((680,440,1045,440),fill=(255,190,130,220),width=5)
        d.line((760,240,820,330,900,240),fill=(255,255,255,220),width=6)
        d.line((900,450,980,540,1040,450),fill=(255,255,255,180),width=6)
        d.text((800,560),"МОДЕЛЬ",font=font(24,True),fill=(255,230,130))
    elif index==5:
        for j in range(5):
            y=300+j*32
            d.arc((700,y,1050,y+90),start=5,end=175,fill=(100+j*20,190,230,180),width=8)
        d.polygon([(980,475),(1010,475),(995,505)],fill=(255,220,130,220))
        d.text((800,560),"МОДЕЛЬ",font=font(24,True),fill=(255,230,130))
    elif index==6:
        d.line((850,210,850,570),fill=(255,255,255,140),width=3)
        d.text((700,590),"ПЛЁНКА",font=font(20,True),fill=(130,220,230))
        d.text((920,590),"НЕБО",font=font(20,True),fill=(130,220,230))
    elif index==3:
        d.rounded_rectangle((700,265,1050,510),radius=20,outline=(255,255,255,180),width=5)
        d.line((730,300,1015,470),fill=(255,220,140,200),width=7)
        d.text((750,535),"СВЕТ НА ПЛЁНКУ",font=font(20,True),fill=(255,220,140))
    add_model_reference(d, im, index)
    lines=wrap(d,desc,font(27),560)
    yy=260
    for line in lines:
        d.text((100,yy),line,font=font(27),fill=(230,240,245)); yy+=42
    d.text((100,590),"РАБОЧИЙ АНИМАТИК · НЕ ФИНАЛЬНАЯ АНИМАЦИЯ",font=font(17,True),fill=(160,185,200))
    im.save(out,quality=95)
def read_wav(path):
    with wave.open(str(path),"rb") as w:
        ch,sw,sr=w.getnchannels(),w.getsampwidth(),w.getframerate()
        raw=w.readframes(w.getnframes())
    if sw!=2: raise ValueError(f"{path}: expected 16-bit PCM")
    import array
    a=array.array("h"); a.frombytes(raw)
    if ch>1: a=array.array("h",[int(sum(a[i:i+ch])/ch) for i in range(0,len(a),ch)])
    if sr!=24000:
        old=list(a); count=round(len(old)*24000/sr)
        a=array.array("h",(int(old[min(len(old)-1,round(i*sr/24000))]) for i in range(count)))
    return a
def write_wav(path,arr):
    import array
    a=array.array("h",(max(-32768,min(32767,int(x))) for x in arr))
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(a.tobytes())
def build_audio(outdir):
    n=TOTAL*24000; mix=[0.0]*n; cues=[]; scene_starts=[]; t=0
    for dur,_,_ in SCENES: scene_starts.append(t); t+=dur
    byscene=[[] for _ in SCENES]
    for filename,speaker,line in CUES:
        sc=int(filename.split("_s")[1].split("_")[0])-1
        byscene[sc].append((filename,speaker,line))
    for si,items in enumerate(byscene[:8]):
        start=scene_starts[si]; end=start+SCENES[si][0]
        clips=[]
        for fn,sp,line in items:
            p=AUDIO/fn
            if not p.is_file(): raise FileNotFoundError(p)
            a=read_wav(p); clips.append((fn,sp,line,a))
        total=sum(len(x[3]) for x in clips)
        gap=0.55
        if clips: gap=min(gap,max(0,(end-start-total/24000)/(len(clips)+1)))
        cursor=start+gap
        for fn,sp,line,a in clips:
            pos=int(cursor*24000)
            for k,v in enumerate(a):
                if pos+k<n: mix[pos+k]+=v*0.78
            dur=len(a)/24000
            cues.append((cursor,cursor+dur,sp,line))
            cursor+=dur+gap
    # Music and FX beds: low-gain and intentionally sparse, preserving dialogue.
    def overlay(path,start,gain,loop_to=None):
        if not path.exists(): return
        a=read_wav(path)
        if loop_to:
            target=int(loop_to*24000); a=(a*(target//len(a)+1))[:target]
        pos=int(start*24000)
        for k,v in enumerate(a):
            if pos+k<n: mix[pos+k]+=v*gain
    overlay(AUDIO/"bed_canopy_shade_v1.wav",SCENES[0][0]+SCENES[1][0],0.10,SCENES[2][0])
    overlay(AUDIO/"sfx_gliss_shimmer_v1.wav",0.0,0.12)
    overlay(AUDIO/"sfx_gliss_shimmer_v1.wav",SCENES[0][0]+SCENES[1][0]+SCENES[2][0]+SCENES[3][0]+5,0.10)
    overlay(AUDIO/"sfx_flashlight_click_v1.wav",SCENES[0][0]+SCENES[1][0]+8,0.18)
    # Jingle reused from the approved series package; if absent, render remains valid without it.
    overlay(BASE/"assets/audio/system/jingle_apochemu_v1.wav",230,0.18)
    peak=max((abs(x) for x in mix),default=1) or 1
    scale=min(1.0,28500/peak)
    write_wav(outdir/"ep002_animatic_audio_v1.wav",(x*scale for x in mix))
    srt=[]
    for i,(a,b,sp,line) in enumerate(cues,1):
        def stamp(v):
            ms=round(v*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
            return f"{h:02}:{m:02}:{s:02},{ms:03}"
        srt += [str(i),f"{stamp(a)} --> {stamp(b)}",f"{sp}: {line}",""]
    (outdir/"ep002_captions_ru_v1.srt").write_text("\n".join(srt),encoding="utf-8")
    return cues
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=OUT)
    p.add_argument("--fps",type=int,default=FPS)
    a=p.parse_args()
    for tool in ("ffmpeg","ffprobe"):
        if not shutil.which(tool): raise SystemExit(f"missing executable: {tool}")
    a.out.mkdir(parents=True,exist_ok=True)
    cards=[]
    for i,sc in enumerate(SCENES,1):
        path=a.out/f"ep002_scene_{i:02d}.png"; make_card(i,sc,path); cards.append((path,sc[0]))
    cues=build_audio(a.out)
    concat=a.out/"frames.ffconcat"
    rows=["ffconcat version 1.0"]
    for path,dur in cards: rows += [f"file '{path.resolve().as_posix()}'",f"duration {dur}"]
    rows += [f"file '{cards[-1][0].resolve().as_posix()}'"]
    concat.write_text("\n".join(rows)+"\n",encoding="utf-8")
    silent=a.out/"ep002_picture_temp.mp4"
    run(["ffmpeg","-y","-hide_banner","-loglevel","error","-safe","0","-i",str(concat),
         "-vf",f"scale={W}:{H},zoompan=z='min(zoom+0.00008,1.035)':d=1:s={W}x{H}:fps={a.fps},format=yuv420p","-t",str(TOTAL),
         "-c:v","libx264","-preset","veryfast","-crf","20",str(silent)])
    master=a.out/"ep002_animatic_v1.mp4"
    caption_path = str((a.out / "ep002_captions_ru_v1.srt").resolve()).replace(":", "\\:")
    subtitle_filter = f"subtitles={caption_path}:force_style='FontName=DejaVu Sans,FontSize=22,Outline=2,Shadow=1,MarginV=35'"
    run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),
         "-i",str(a.out/"ep002_animatic_audio_v1.wav"),"-i",str(a.out/"ep002_captions_ru_v1.srt"),
         "-map","0:v:0","-map","1:a:0","-vf",subtitle_filter,
         "-c:v","libx264","-preset","veryfast","-crf","20","-r",str(a.fps),"-c:a","aac","-b:a","192k",
         "-t",str(TOTAL),"-movflags","+faststart",str(master)])
    silent.unlink(missing_ok=True); concat.unlink(missing_ok=True)
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height,r_frame_rate,duration","-of","json",str(master)]))
    duration=float(probe["format"]["duration"])
    video=next(s for s in probe["streams"] if s["codec_type"]=="video")
    audio=next(s for s in probe["streams"] if s["codec_type"]=="audio")
    qc={"episode_id":"apo-chemu-002","artifact":master.name,"duration_sec":duration,
        "target_duration_sec":TOTAL,"fps":video["r_frame_rate"],"width":video["width"],
        "height":video["height"],"audio_codec":audio["codec_type"],"voice_cues":len(cues),
        "captions":len(cues),"scene_durations_sec":[x[0] for x in SCENES],
        "status":"PASS" if abs(duration-TOTAL)<=0.08 and len(cues)==30 else "FAIL",
        "classification":"EDITORIAL_ANIMATIC_NOT_FINAL_ANIMATION"}
    (a.out/"ep002_animatic_qc.json").write_text(json.dumps(qc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(qc,ensure_ascii=False))
    if qc["status"]!="PASS": raise SystemExit(2)
if __name__=="__main__": main()
