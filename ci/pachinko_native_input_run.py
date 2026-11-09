#!/usr/bin/env python3
"""Execute and evaluate native Stella 6.7.1, real-ROM input trials.

These are isolated genuine emulator launches. No X11 key events and no
injected game RAM. The only control is Stella's own EventHandler entrypoint.
"""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter

rom, stella, out = map(lambda a: Path(a).resolve(), sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)
expected = "23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5"
names = ("frame","scanlines","swcha","fire_pin_high","player_x","player_y","dead",
         "swing","previous_fire","hp0","hp1","timer0","timer1","tick")
cases = [("R", i) for i in range(1,11)] + [
    ("L",1), ("U",1), ("D",1), ("F",1), ("RF",1), ("RESET",1), ("NEUTRAL",1)
]
assert stella.is_file(), stella
assert rom.is_file(), rom

def parse(path):
    frames, tx = [], []
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("PACHINKO_FRAME,"):
            v = line.split(",")
            if len(v) == len(names)+1:
                try: frames.append(dict(zip(names,map(int,v[1:]))))
                except ValueError: pass
        elif line.startswith("PACHINKO_TX,"):
            v = line.split(",")
            if len(v)==9:
                try: tx.append(dict(zip(
                    ("frame","scenario","right","left","up","down","fire","reset"),
                    [int(v[1]),v[2]]+[int(x) for x in v[3:]]
                )))
                except ValueError: pass
    return frames, tx

def check(case, frames, tx, rc, error):
    failures = []
    def require(cond, what):
        if not cond: failures.append(what)
    require(rc==0 and error is None, f"process rc={rc} / {error}")
    require(len(frames)>=43, f"only {len(frames)} frames")
    if not frames: return failures, {}
    fnum=[f["frame"] for f in frames]
    require(len(fnum)==len(set(fnum)), "duplicate native frame numbers")
    require(all(b==a+1 for a,b in zip(fnum,fnum[1:])), "nonsequential native frames")
    require(not [f for f in frames if f["frame"]>4 and f["scanlines"]!=262],
            "non-262 NTSC frame after startup")
    early=[f for f in frames if 5<=f["frame"]<=9]
    require(len(early)>=3, "missing stable baseline frames")
    base=early[-1] if early else frames[0]
    require((base["player_x"],base["player_y"],base["dead"])==(76,90,0),
            f"unexpected baseline {base['player_x']},{base['player_y']},dead={base['dead']}")
    # EventHandler poll is coarser than Atari TIA frames in this build.
    # Hardware read-side controller signals (SWCHA/INPT4), not TX counts, are the oracle.
    require(len(tx)>=1, "missing startup EventHandler diagnostic")
    require(all(t["scenario"]==case for t in tx),"wrong scenario in EventHandler trace")
    held=[f for f in frames if 13<=f["frame"]<=20]
    release=[f for f in frames if 32<=f["frame"]<=43]
    require(len(held)==8 and len(release)==12,"missing held/release frames")
    masked={"R":0x80,"L":0x40,"U":0x10,"D":0x20,
            "RF":0x80,"RESET":0x80}
    mask=masked.get(case)
    if mask:
        require(all((f["swcha"] & mask)==0 for f in held),
                f"RIOT SWCHA never/rarely shows commanded {case} held low")
    else:
        require(all((f["swcha"]&0xF0)==0xF0 for f in held),
                "unexpected joystick line low during FIRE/NEUTRAL")
    if case in ("F","RF"):
        require(all(f["fire_pin_high"]==0 for f in held),
                "TIA fire pin did not go low on held FIRE")
        require(any(f["previous_fire"]==1 for f in frames if 13<=f["frame"]<=22),
                "ROM did not record PreviousFire during FIRE")
    else:
        require(all(f["fire_pin_high"]==1 for f in held),
                "FIRE incorrectly held")
    require(all((f["swcha"]&0xF0)==0xF0 and f["fire_pin_high"]==1
                for f in release), "released signal not neutral at RIOT/TIA")
    live=[f for f in frames if 12<=f["frame"]<=30 and f["dead"]==0]
    b_x,b_y=base["player_x"],base["player_y"]
    if case in ("R","RF","RESET"):
        require(any(f["player_x"]>b_x for f in live),
                "no rightward movement after RIOT Right=0")
    if case=="L":
        require(any(f["player_x"]<b_x for f in live),"no leftward movement")
    if case=="U":
        require(any(f["player_y"]<b_y for f in live),"no upward movement")
    if case=="D":
        require(any(f["player_y"]>b_y for f in live),"no downward movement")
    if case=="NEUTRAL":
        require(all((f["player_x"],f["player_y"])==(b_x,b_y) for f in release),
                "neutral changed position")
    if case=="RESET":
        require(any(f["player_x"]==76 and f["player_y"]==90
                    for f in frames if 30<=f["frame"]<=40),
                "GAME RESET did not restore start position")
    if case not in ("RESET",):
        tail=[f for f in release if 35<=f["frame"]<=43 and f["dead"]==0]
        require(len(tail)>=7, "not enough post-release alive frames")
        require(len({(f["player_x"],f["player_y"]) for f in tail})<=1,
                "player continued moving after release")
    summary={
        "baseline":(b_x,b_y,base["dead"]),
        "last":(frames[-1]["player_x"],frames[-1]["player_y"],frames[-1]["dead"]),
        "frame_count":len(frames),
        "time_span_native_frames":[min(fnum),max(fnum)],
        "held_swcha":[f["swcha"] for f in held],
        "held_fire_pin":[f["fire_pin_high"] for f in held],
        "movement_bounds":{
            "x":[min(f["player_x"] for f in frames),max(f["player_x"] for f in frames)],
            "y":[min(f["player_y"] for f in frames),max(f["player_y"] for f in frames)]},
        "swing_max":max(f["swing"] for f in frames),
        "previous_fire_seen":any(f["previous_fire"] for f in frames),
        "unique_ntsc_lines":sorted(set(f["scanlines"] for f in frames[4:])),
        "tx_commands":len(tx)
    }
    return failures,summary

results=[]
for scenario,idx in cases:
    h=hashlib.sha256(rom.read_bytes()).hexdigest()
    if h != expected or rom.stat().st_size != 16384:
        raise RuntimeError("ROM bytes changed before trial")
    tag=f"{scenario}_{idx:02d}"
    log=out/f"{tag}.stderr.log"
    stdout=out/f"{tag}.stdout.log"
    env=dict(os.environ, PACHINKO_CASE=scenario, SDL_VIDEODRIVER="x11",
             SDL_AUDIODRIVER="dummy", LC_ALL="C")
    cmd=[str(stella),"-fullscreen","1","-vsync","0","-speed","100",
         "-turbo","0","-video","software","-autopause","0",
         "-bs","F6","-audio.enabled","0",str(rom)]
    err=None
    try:
        with log.open("wb") as e,stdout.open("wb") as o:
            rc=subprocess.run(cmd,stdout=o,stderr=e,env=env,timeout=13).returncode
    except subprocess.TimeoutExpired:
        rc=124
        err="Stella did not exit at prescribed native frame 50 within 13s"
    frames,tx=parse(log)
    fails,info=check(scenario,frames,tx,rc,err)
    results.append({"trial":tag,"scenario":scenario,"rom_sha256":h,
                    "process_exit":rc,"status":"PASS" if not fails else "FAIL",
                    "failures":fails,**info,
                    "trace_file":log.name,"stdout_file":stdout.name})
    print(f"{tag} {results[-1]['status']}: "
          f"frames={len(frames)} TX={len(tx)} "
          f"failures={'; '.join(fails)[:200]}",flush=True)

right=[r for r in results if r["scenario"]=="R"]
repro=all(r["status"]=="PASS" for r in right) and len({
    (tuple(r.get("movement_bounds",{}).get("x",[])),
     tuple(r.get("movement_bounds",{}).get("y",[])),
     tuple(r.get("last",[]))) for r in right})==1
all_pass=all(r["status"]=="PASS" for r in results)
report={"status":"PASS" if all_pass and repro else "NEEDS_REVIEW",
        "pilot_pass":all_pass and repro,"replay_right_10_of_10_repro":repro,
        "cases":len(results),"passed":sum(r["status"]=="PASS" for r in results),
        "failed":sum(r["status"]!="PASS" for r in results),
        "game_sha256":expected,
        "emulator":"official Stella 6.7.1 pinned commit, temporary native EventHandler frame injection",
        "input_path":"Frame-synchronous virtual Controller::read(DigitalPin) -> RIOT SWCHA/TIA INPT4 -> unchanged ROM movement",
        "no_x11_key_events":True,"no_game_code_changes":True,
        "not_official_verification":True,"results":results}
(out/"pilot_report.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({"status":report["status"],"passed":report["passed"],
                  "failed":report["failed"],"repro":report["replay_right_10_of_10_repro"]},indent=2))
sys.exit(0 if report["pilot_pass"] else 1)
