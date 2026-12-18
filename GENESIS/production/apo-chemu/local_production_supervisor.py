#!/usr/bin/env python3
"""GENESIS autonomous local production supervisor; no GitHub runtime dependency."""
import argparse, hashlib, json, shutil, signal, sqlite3, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/"GENESIS/production/apo-chemu"
QUEUE=BASE/"build_ep001_shot_queue.py"
WORK=ROOT/"build"/"genesis-local-production"
DB=WORK/"production.sqlite3"
MASTER=BASE/"assets/release/ep001/ep001_master_16x9_v1.mp4"
STOP=False
def utc(): return datetime.now(timezone.utc).isoformat()
def db():
    WORK.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=30)
    c.execute("CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,status TEXT NOT NULL,attempts INTEGER NOT NULL DEFAULT 0,started TEXT,finished TEXT,heartbeat TEXT,exit_code INTEGER,master_path TEXT,master_sha256 TEXT,duration REAL,error TEXT)")
    c.execute("INSERT OR IGNORE INTO jobs(id,status) VALUES('EP001','QUEUED')")
    c.commit(); return c
def log(msg):
    WORK.mkdir(parents=True,exist_ok=True); line=f"{utc()} {msg}"; print(line,flush=True)
    with (WORK/"supervisor.log").open("a",encoding="utf-8") as f:f.write(line+"\n")
def run(cmd):
    log("$ "+" ".join(map(str,cmd)))
    return subprocess.run(list(map(str,cmd)),cwd=ROOT,check=False)
def verify():
    if not MASTER.is_file() or MASTER.stat().st_size<100000: raise RuntimeError(f"master missing/too small: {MASTER}")
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-show_entries","stream=codec_type,codec_name,width,height,sample_rate,channels","-of","json",str(MASTER)],capture_output=True,text=True,check=True)
    info=json.loads(p.stdout); streams=info.get("streams",[])
    if not any(x.get("codec_type")=="video" for x in streams): raise RuntimeError("master has no video")
    if not any(x.get("codec_type")=="audio" for x in streams): raise RuntimeError("master has no audio")
    duration=float(info["format"]["duration"])
    if not 259<=duration<=261: raise RuntimeError(f"runtime {duration:.3f}s outside 260s ±1s")
    h=hashlib.sha256()
    with MASTER.open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):h.update(chunk)
    return duration,h.hexdigest(),info
def execute(max_attempts=3):
    c=db(); row=c.execute("SELECT status,attempts FROM jobs WHERE id='EP001'").fetchone()
    if row[0]=="VERIFIED": log("Already VERIFIED; use --force to rebuild"); return 0
    attempts=row[1]
    while attempts<max_attempts and not STOP:
        attempts+=1; c.execute("UPDATE jobs SET status='RUNNING',attempts=?,started=?,heartbeat=?,finished=NULL,error=NULL WHERE id='EP001'",(attempts,utc(),utc()));c.commit()
        log(f"EP001 attempt {attempts}/{max_attempts}")
        try:
            if run([sys.executable,QUEUE,"--check"]).returncode: raise RuntimeError("shot queue validation failed")
            if run([sys.executable,QUEUE,"--render","--out","build/ep001/shots"]).returncode: raise RuntimeError("render/conform/QC failed")
            duration,digest,info=verify()
            (WORK/"master-verification.json").write_text(json.dumps({"verified_at":utc(),"duration_seconds":duration,"sha256":digest,"ffprobe":info},indent=2)+"\n",encoding="utf-8")
            c.execute("UPDATE jobs SET status='VERIFIED',finished=?,heartbeat=?,exit_code=0,master_path=?,master_sha256=?,duration=?,error=NULL WHERE id='EP001'",(utc(),utc(),str(MASTER),digest,duration));c.commit()
            log(f"VERIFIED {duration:.3f}s sha256={digest}"); return 0
        except Exception as e:
            c.execute("UPDATE jobs SET status='RETRY_WAIT',finished=?,heartbeat=?,exit_code=1,error=? WHERE id='EP001'",(utc(),utc(),str(e)));c.commit();log(f"FAILED: {e}")
            if attempts<max_attempts and not STOP: time.sleep(min(60*attempts,300))
    if STOP:return 130
    c.execute("UPDATE jobs SET status='FAILED',finished=? WHERE id='EP001'",(utc(),));c.commit();return 1
def main():
    global STOP
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--once",action="store_true");ap.add_argument("--daemon",action="store_true");ap.add_argument("--force",action="store_true");ap.add_argument("--interval",type=int,default=300);ap.add_argument("--max-attempts",type=int,default=3);a=ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"): log("ERROR: install FFmpeg first");return 2
    if a.force:
        c=db();c.execute("UPDATE jobs SET status='QUEUED',attempts=0,error=NULL WHERE id='EP001'");c.commit();c.close()
    signal.signal(signal.SIGTERM,lambda *_:globals().__setitem__("STOP",True));signal.signal(signal.SIGINT,lambda *_:globals().__setitem__("STOP",True))
    if not a.daemon:return execute(a.max_attempts)
    c=db();c.execute("UPDATE jobs SET status='RETRY_WAIT',error=COALESCE(error,'Recovered after supervisor restart') WHERE id='EP001' AND status='RUNNING'");c.commit();c.close()
    log("LOCAL AUTONOMOUS SUPERVISOR ONLINE; no GitHub Actions/API needed")
    while not STOP:
        c=db();status=c.execute("SELECT status FROM jobs WHERE id='EP001'").fetchone()[0];c.close()
        if status != "VERIFIED":execute(a.max_attempts)
        for _ in range(max(1,a.interval)):
            if STOP:break
            time.sleep(1)
    log("Supervisor stopped cleanly");return 0
if __name__=="__main__":raise SystemExit(main())
