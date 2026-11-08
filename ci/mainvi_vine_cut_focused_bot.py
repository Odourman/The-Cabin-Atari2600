#!/usr/bin/env python3
"""Bounded natural top-vine-cut attempt in the unchanged real F6 ROM.

Control through genuine X11 joystick/FIRE/F2 only; all ROM/RIOT state is
READ-ONLY telemetry. Monster strikes are NOT a prerequisite for this test.

The upper vine root is row0,col8, at x80..83,y46..53.
Approach side-on: girl at x65..68,y46..48, aim RIGHT, axe x+8..15,y+4..11.
This keeps the girl's collision box away from the capturing tip.
"""
import csv,json,sys,time,subprocess
from pathlib import Path
from mainvi_video_state_fields import NAMES

native=Path(sys.argv[1]);out=Path(sys.argv[2]);seconds=float(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
t0=time.monotonic()
pressed=set();stage="move_left";goal_x=66;goal_y=47
f_last=-1;last=None;attempt=1;resets=0;start_f=None;stage_f=0
death_f=None;reset_f=None;done_at=None;cut=None;swing_first=None
errors=[];events=[];root_seen=0;valid_position=False
inputlog=(out/"vine-controller-key-events.csv").open("w",newline="")
writer=csv.writer(inputlog)
writer.writerow(["wall_seconds","native_frame","attempt","event","key_or_detail","player_x","player_y"])
inputlog.flush()

def key(name,down,f=-1):
    if (name in pressed)==down:return
    cmd="keydown" if down else "keyup"
    r=subprocess.run(["xdotool",cmd,name],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=2,text=True)
    if r.returncode:raise RuntimeError(f"xdotool {cmd} {name}: {r.stderr}")
    if down:pressed.add(name)
    else:pressed.discard(name)
    writer.writerow([round(time.monotonic()-t0,3),f,attempt,cmd,name,"",""])
    inputlog.flush()

def log(f,kind,s=None,detail=""):
    event={"frame":f,"attempt":attempt,"type":kind,"detail":detail}
    events.append(event)
    writer.writerow([round(time.monotonic()-t0,3),f,attempt,kind,str(detail),
                     s["player_x"] if s else "",s["player_y"] if s else ""])
    inputlog.flush()
    if kind in ("position_confirmed","root_observed","swing_confirmed","vine_cut","dead","F2_reset","failure"):
        print(json.dumps(event),flush=True)

def release_all(f=-1):
    for name in list(pressed):key(name,False,f)

def parse(line):
    try:
        vals=list(map(int,line.rstrip().split(",")[1:]))
        if len(vals)==len(NAMES)+1:return vals[0],dict(zip(NAMES,vals[1:]))
    except ValueError:pass
    return None,None

def advance(newstage,f,s):
    global stage,stage_f
    release_all(f)
    stage=newstage;stage_f=f
    log(f,"stage",s,newstage)

def root_bit(s):
    return bool(s["vine_map_01"]&16)

def top_bitcount(s):
    return sum(s[f"vine_map_{i:02d}"].bit_count() for i in range(15))

def observe(prev,f,s):
    global cut,root_seen,swing_first
    if root_bit(s):root_seen+=1
    if s["swing"]>0 and swing_first is None:
        swing_first=f;log(f,"swing_confirmed",s,{"Swing":s["swing"],"Aim":s["attack_dir"]})
    if prev is None or prev[0]!=f-1:return
    p=prev[1]
    if p["dead"] or s["dead"]:return
    removed=sum((p[f"vine_map_{i:02d}"]&(~s[f"vine_map_{i:02d}"]&255)).bit_count()
                for i in range(15))
    previous_tip=p["tip_row0"];new_tip=s["tip_row0"]
    retracted=previous_tip!=255 and (new_tip==255 or new_tip<previous_tip)
    hit=s["swing_hit"]==1 and (p["swing"]>0 or s["swing"]>0)
    if removed>0 and retracted and hit and s["captured"]==0:
        cut={
          "frame":f,"attempt":attempt,"removed_vine_bits":removed,
          "root_before":root_bit(p),"root_after":root_bit(s),
          "tip_row_before":previous_tip,"tip_row_after":new_tip,
          "cut_cell_before":p["cut_cell0"],"cut_cell_after":s["cut_cell0"],
          "SwingHit":s["swing_hit"],"girl_x":s["player_x"],"girl_y":s["player_y"],
          "attack_dir":s["attack_dir"],"axe_x":s["axe_x"],"axe_y":s["axe_y"],
        }
        log(f,"vine_cut",s,cut)

try:
    with native.open("r",errors="replace") as stream:
        # Follow LIVE frames only; emulator warm-up and natural F2 reset may
        # already have written old frames before this controller starts.
        stream.seek(0,2)
        while time.monotonic()-t0<seconds:
            line=stream.readline()
            if not line:
                time.sleep(.018);continue
            if not line.startswith("THECABIN_VIDEO_STATE,"):continue
            f,s=parse(line)
            if s is None or f<=f_last:continue
            f_last=f
            if start_f is None:
                start_f=f;stage_f=f;log(f,"start",s,{"goal_x":goal_x,"goal_y":goal_y})
            previous=last
            observe(previous,f,s)
            last=(f,s)
            if cut:
                release_all(f)
                if done_at is None:done_at=time.monotonic()
                if time.monotonic()-done_at>1:break
                continue
            if s["dead"] and stage not in ("dead","reset"):
                log(f,"dead",s,{"stage":stage,"x":s["player_x"],"y":s["player_y"]})
                advance("dead",f,s);death_f=f
            if stage=="dead":
                release_all(f)
                if f-death_f>24:
                    if resets>=2:
                        errors.append("MAX_2_RETRIES");break
                    key("F2",True,f)
                    time.sleep(.11)
                    key("F2",False,f)
                    resets+=1;reset_f=f
                    advance("reset",f,s)
                    log(f,"F2_reset",s,{"resets":resets})
                continue
            if stage=="reset":
                if not s["dead"] and (s["player_x"],s["player_y"])==(76,90) and f>reset_f+2:
                    attempt+=1
                    start_f=f
                    stage="move_left";stage_f=f;last=None
                    swing_first=None
                    log(f,"reset_confirmed",s,attempt)
                elif f-reset_f>90:
                    errors.append("RESET_INPUT_NOT_ACKNOWLEDGED");break
                continue
            if stage=="move_left":
                if s["player_x"]<=goal_x:
                    advance("move_up",f,s)
                else:
                    key("Left",True,f)
                if f-stage_f>160:
                    errors.append("LEFT_MOVE_NOT_REACHING_X66");break
            elif stage=="move_up":
                if s["player_y"]<=goal_y:
                    advance("face_right",f,s)
                else:
                    key("Up",True,f)
                if f-stage_f>165:
                    errors.append("UP_MOVE_NOT_REACHING_Y47");break
            elif stage=="face_right":
                if s["attack_dir"]==1:
                    release_all(f)
                    if not (64<=s["player_x"]<=70 and 46<=s["player_y"]<=53):
                        errors.append(f"UNSAFE_POSITION_{s['player_x']}_{s['player_y']}")
                        break
                    valid_position=True
                    log(f,"position_confirmed",s,{"aim":1,"x":s["player_x"],"y":s["player_y"]})
                    advance("fire",f,s)
                    key("space",True,f)
                else:
                    key("Right",True,f)
                if f-stage_f>95:
                    errors.append("RIGHT_AIM_NOT_CONFIRMED");break
            elif stage=="fire":
                key("space",True,f)
                if f-stage_f>650:
                    errors.append("NO_REAL_VINE_CUT_IN_650_FRAMES");break
                if f-stage_f>80 and swing_first is None:
                    errors.append("FIRE_INPUT_NOT_OBSERVED");break
                if f%80==0:
                    log(f,"status",s,{"root":root_bit(s),"top_cells":top_bitcount(s),
                       "tip_row0":s["tip_row0"],"swing":s["swing"],
                       "girl_x":s["player_x"],"girl_y":s["player_y"],
                       "monster_hp":[s["hp0"],s["hp1"]]})
            if s["captured"]:
                errors.append("GIRL_CAPTURED_AT_SIDE_POSITION")
                log(f,"failure",s,errors[-1]);break
finally:
    release_all(f_last)
    inputlog.close()
report={"status":"CUT_OBSERVED" if cut else "NEEDS_REVIEW","cut":cut,
        "attempts":attempt,"resets":resets,"native_frames":f_last,
        "root_seen_in_postframe_states":root_seen,
        "position_confirmed":valid_position,"first_swing_frame":swing_first,
        "errors":errors,"events":events,
        "provenance":"native Stella 6.7.1; unchanged exact F6 ROM; real X11 joystick/space/F2 inputs; read-only per-frame state"}
(out/"vine-controller-results.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","cut","attempts","resets","native_frames","root_seen_in_postframe_states","position_confirmed","first_swing_frame","errors")},indent=2),flush=True)
if not cut:sys.exit(2)
