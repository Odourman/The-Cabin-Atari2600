#!/usr/bin/env python3
"""Focused real-Stella X11 input test: hit ONE monster before body collision.

No game RAM/ROM modifications. Reads native per-frame RIOT state and presses
only real directional keys, fire and F2. At most 3 natural retries. Stop with
a diagnostic failure if real FIRE/aim is not observed, rather than loop blindly.
"""
import csv,json,sys,time,subprocess
from pathlib import Path
from mainvi_video_state_fields import NAMES

src=Path(sys.argv[1]); out=Path(sys.argv[2]); limit=float(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
t0=time.monotonic(); stage="boot"; last_frame=-1; attempt=1
first_door=None; target_dir=None; aim_since=None; fire_since=None
swing_seen=False; hit=None; death_at=None; resets=0
reset_sent_frame=None; pressed=set(); events=[]; last=None
done_at=None; fatal=None; retry_fire=0
csvfile=(out/"monster-hit-controller.csv").open("w",newline="")
writer=csv.writer(csvfile)
writer.writerow(["wall_seconds","native_frame","attempt","event","x","y","details"]);csvfile.flush()

def key(action,name):
    result=subprocess.run(["xdotool",action,name],capture_output=True,text=True,timeout=2)
    if result.returncode:raise RuntimeError(f"xdotool {action} {name}: {result.stderr}")
    if action=="keydown":pressed.add(name)
    if action=="keyup":pressed.discard(name)

def log(f,name,s=None,detail=""):
    obj={"frame":f,"attempt":attempt,"event":name,"detail":str(detail)}
    events.append(obj)
    writer.writerow([round(time.monotonic()-t0,3),f,attempt,name,
                     s.get("player_x","") if s else "",
                     s.get("player_y","") if s else "",str(detail)])
    csvfile.flush()
    print(json.dumps(obj),flush=True)

def release_all():
    for n in list(pressed):key("keyup",n)

def parse(line):
    try:
        v=[int(x) for x in line.rstrip().split(",")[1:]]
        if len(v)==len(NAMES)+1:return (v[0],dict(zip(NAMES,v[1:])))
    except ValueError:pass
    return None,None

def reset_attempt(f,s):
    global attempt,first_door,target_dir,aim_since,fire_since,swing_seen
    global death_at,stage,last,retry_fire
    release_all()
    attempt+=1
    first_door=None;target_dir=None;aim_since=None;fire_since=None
    swing_seen=False;death_at=None;last=None;retry_fire=0
    stage="boot"
    log(f,"natural_reset_confirmed",s,"F2 reset in actual F6 ROM")

# Read the initial (cold-start) door choice and start from LIVE last frame.
with src.open("r",errors="replace") as inp:
    old=inp.readlines()
    initial=next((parse(q) for q in old if q.startswith("THECABIN_VIDEO_STATE,")),(None,None))
    if initial[1]:
        first_door=0 if initial[1]["door_timer0"]<initial[1]["door_timer1"] else 1
    latest=next((parse(q) for q in reversed(old) if q.startswith("THECABIN_VIDEO_STATE,")),(None,None))
    pending=latest if latest[1] else None
    try:
        while time.monotonic()-t0<limit:
            if pending:
                f,s=pending;pending=None
            else:
                line=inp.readline()
                if not line:
                    time.sleep(.015);continue
                if not line.startswith("THECABIN_VIDEO_STATE,"):continue
                f,s=parse(line)
            if s is None or f<=last_frame:continue
            prev=last
            last=(f,s);last_frame=f
            if stage=="boot":
                if first_door is None:
                    first_door=0 if s["door_timer0"]<s["door_timer1"] else 1
                target_dir=0 if first_door==0 else 1
                log(f,"first_door",s,f"door={first_door}, aim_dir={target_dir}")
                # This deliberately does not use the failed multi-goal controller.
                if s["attack_dir"]!=target_dir:
                    key("keydown","Left" if target_dir==0 else "Right")
                    stage="orient";aim_since=f
                    log(f,"aim_keydown",s,f"dir={target_dir}")
                else:
                    key("keydown","space")
                    stage="fire";fire_since=f
                    log(f,"fire_keydown",s,"start held FIRE; wait for actual Swing >0")
            elif stage=="orient":
                if s["attack_dir"]==target_dir:
                    release_all()
                    key("keydown","space")
                    stage="fire";fire_since=f
                    log(f,"aim_confirmed_and_fire",s,
                        f"attack_dir={target_dir}, girl_x={s['player_x']}")
                elif f-aim_since>95:
                    fatal="DIRECTION_INPUT_NOT_OBSERVED"
                    log(f,"input_failure",s,fatal);break
            elif stage=="fire":
                if s["swing"]>0 and not swing_seen:
                    swing_seen=True
                    log(f,"fire_confirmed",s,
                        f"Swing={s['swing']}, AttackDir={s['attack_dir']}")
                if prev and not prev[1]["dead"] and not s["dead"]:
                    for i in (0,1):
                        h0=prev[1][f"hp{i}"];h1=s[f"hp{i}"]
                        if h0>h1 and s["swing_hit"]==1:
                            hit={"frame":f,"attempt":attempt,"monster":i,
                                 "hp_before":h0,"hp_after":h1,"player_x":s["player_x"],
                                 "monster_x":s[f"monster_x{i}"],"attack_dir":s["attack_dir"]}
                            log(f,"MONSTER_HIT_CONFIRMED",s,json.dumps(hit))
                            done_at=time.monotonic()
                            release_all();stage="after_hit"
                            break
                if stage=="after_hit":continue
                if not swing_seen and f-fire_since>60:
                    if retry_fire==0:
                        release_all()
                        time.sleep(.025)
                        key("keydown","space")
                        retry_fire=1
                        fire_since=f
                        log(f,"fire_retry",s,"no Swing observed first 60 frames")
                    else:
                        fatal="FIRE_INPUT_NOT_OBSERVED"
                        log(f,"input_failure",s,fatal);break
                if s["dead"]:
                    release_all();death_at=f;stage="dead"
                    log(f,"death",s,f"before monster hit; swing_seen={swing_seen}")
            elif stage=="after_hit":
                if time.monotonic()-done_at>1.2:break
            elif stage=="dead":
                if f-death_at>=25:
                    if resets>=3:
                        fatal="MAX_RETRIES_WITHOUT_HIT";break
                    key("keydown","F2")
                    time.sleep(.11)
                    key("keyup","F2")
                    resets+=1;reset_sent_frame=f
                    stage="await_reset"
                    log(f,"F2_reset_key",s,f"resets={resets}")
            elif stage=="await_reset":
                if not s["dead"] and (s["player_x"],s["player_y"])==(76,90) and f>reset_sent_frame+2:
                    reset_attempt(f,s)
                elif f-reset_sent_frame>80:
                    fatal="F2_RESET_NOT_OBSERVED";break
    finally:
        release_all()
        csvfile.close()

report={"status":"HIT_OBSERVED" if hit else "NEEDS_REVIEW","hit":hit,
        "fire_was_registered":swing_seen or hit is not None,
        "attempts":attempt,"resets":resets,"last_frame":last_frame,
        "failure_reason":fatal,"events":events,
        "provenance":"natural X11 joystick/FIRE/F2 in real unmodified game ROM; only read-only TIA/RIOT RAM monitor"}
(out/"monster-hit-controller-report.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","hit","attempts","resets","failure_reason")},indent=2),flush=True)
if not hit:sys.exit(2)
