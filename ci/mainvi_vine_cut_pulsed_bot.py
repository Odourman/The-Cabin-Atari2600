#!/usr/bin/env python3
"""VINE CUT V2: REAL X11 key pulses + read-only native Stella frame feedback.

The original controller held Left until its delayed position appeared, then
immediately switched to Up. X11/SDL input lag of ~40 native frames meant the
held Left input continued to move the girl far past its target. This version
sends a deliberately short pulse, releases the key, WAITS for its effects
to settle in the native ROM before reading positions and sending another key.
Nothing ever edits, injects or patches the game's running RAM/ROM.
"""
import csv,json,sys,time,subprocess
from pathlib import Path
from mainvi_video_state_fields import NAMES

source=Path(sys.argv[1]);out=Path(sys.argv[2]);timeout=float(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
started=time.monotonic();events=[];held=set();stage="left_pulse";last=None
f_last=-1;stage_f=-1;settled_f=-1;pulse_count=0
attempt=1;resets=0;dead_f=None;reset_f=None;done_t=None
cut=None;first_swing=None;root_seen=0;position_confirmed=False
errors=[];fire_f=None
csvhandle=(out/"vine-controller-key-events.csv").open("w",newline="")
writer=csv.writer(csvhandle)
writer.writerow(["wall_s","frame","attempt","type","detail","x","y"])
csvhandle.flush()

def note(f,kind,s=None,value=""):
    item={"frame":f,"attempt":attempt,"event":kind,"detail":value}
    events.append(item)
    writer.writerow([round(time.monotonic()-started,3),f,attempt,kind,
                     str(value),s.get("player_x","") if s else "",s.get("player_y","") if s else ""])
    csvhandle.flush()
    if kind in ("start","pulse","pulse_result","position_confirmed",
                "first_root","swing","CUT","death","F2","failure"):
        print(json.dumps(item),flush=True)

def key(name,down,f):
    if (name in held)==down:return
    kind="keydown" if down else "keyup"
    response=subprocess.run(["xdotool",kind,name],capture_output=True,text=True,timeout=2)
    if response.returncode:raise RuntimeError(f"xdotool {kind} {name}: {response.stderr}")
    if down:held.add(name)
    else:held.discard(name)
    writer.writerow([round(time.monotonic()-started,3),f,attempt,kind,name,"",""])
    csvhandle.flush()

def release(f):
    for name in list(held):key(name,False,f)

def pulse(name,seconds,f,s):
    global pulse_count
    release(f)
    key(name,True,f)
    time.sleep(seconds)
    key(name,False,f)
    pulse_count+=1
    note(f,"pulse",s,{"key":name,"duration_s":seconds,"number":pulse_count})
    # Latency measured in earlier failures: both keydown and keyup appear
    # about 40 TIA frames AFTER the host sends them. Wait for both.
    return f + 95 + round(75*seconds)

def parse(line):
    try:
        v=[int(x) for x in line.rstrip().split(",")[1:]]
        if len(v)==len(NAMES)+1:return v[0],dict(zip(NAMES,v[1:]))
    except ValueError:pass
    return None,None

def root(s):
    return bool(s["vine_map_01"] & 16)

def check_transition(old,f,s):
    global cut,first_swing,root_seen
    if root(s):
        root_seen+=1
        if root_seen==1:note(f,"first_root",s,{"tip_row0":s["tip_row0"]})
    if s["swing"]>0 and first_swing is None:
        first_swing=f;note(f,"swing",s,{"swing":s["swing"],"aim":s["attack_dir"]})
    if not old or old[0]!=f-1:return
    p=old[1]
    if p["dead"] or s["dead"] or s["captured"]:return
    count=sum((p[f"vine_map_{i:02d}"] & (~s[f"vine_map_{i:02d}"]&255)).bit_count()
              for i in range(15))
    prior=p["tip_row0"];after=s["tip_row0"]
    retract=prior!=255 and (after==255 or after<prior)
    active=s["swing_hit"]==1 and (s["swing"]>0 or p["swing"]>0)
    if count and retract and active:
        cut={"frame":f,"attempt":attempt,"map_removed_cells":count,
             "top_tip_before":prior,"top_tip_after":after,
             "root_before":root(p),"root_after":root(s),
             "swing_hit":s["swing_hit"],"attack_dir":s["attack_dir"],
             "x":s["player_x"],"y":s["player_y"],
             "axe_x":s["axe_x"],"axe_y":s["axe_y"]}
        note(f,"CUT",s,cut)

def transition(new,f,s):
    global stage,stage_f
    stage=new;stage_f=f;note(f,"stage",s,new)

try:
    with source.open("r",errors="replace") as stream:
        stream.seek(0,2)  # no buffered warmup frames, only LIVE frames
        while time.monotonic()-started < timeout:
            line=stream.readline()
            if not line:
                time.sleep(.018);continue
            if not line.startswith("THECABIN_VIDEO_STATE,"):continue
            f,s=parse(line)
            if s is None or f<=f_last:continue
            if f_last==-1:
                note(f,"start",s,"naturally F2-reset exact F6 ROM; target x66 y47")
                stage_f=f
            old=last;last=(f,s);f_last=f
            check_transition(old,f,s)
            if cut:
                release(f)
                if done_t is None:done_t=time.monotonic()
                if time.monotonic()-done_t>=.8:break
                continue
            if s["dead"] and stage not in ("dead","reset"):
                release(f);dead_f=f
                transition("dead",f,s)
                note(f,"death",s,{"x":s["player_x"],"y":s["player_y"]})
            if stage=="dead":
                if f-dead_f>24:
                    if resets>=1:errors.append("DEFEATED_TWICE");break
                    key("F2",True,f);time.sleep(.12);key("F2",False,f)
                    reset_f=f;resets+=1
                    transition("reset",f,s);note(f,"F2",s,"natural console reset")
                continue
            if stage=="reset":
                if not s["dead"] and (s["player_x"],s["player_y"])==(76,90) and f>reset_f+2:
                    attempt+=1;last=None;first_swing=None;root_seen=0
                    pulse_count=0
                    transition("left_pulse",f,s)
                elif f-reset_f>100:
                    errors.append("RESET_NOT_ACKNOWLEDGED");break
                continue
            if s["captured"]:
                errors.append("CAPTURED_DURING_SIDE_APPROACH");break
            if stage=="left_pulse":
                dx=s["player_x"]-66
                if 64<=s["player_x"]<=68:
                    transition("up_pulse",f,s)
                else:
                    name="Left" if dx>0 else "Right"
                    duration=max(.045,min(.17,abs(dx)/75.0))
                    settled_f=pulse(name,duration,f,s)
                    transition("left_settle",f,s)
            elif stage=="left_settle":
                if f>=settled_f:
                    note(f,"pulse_result",s,{"x":s["player_x"],"goal_x":66})
                    if pulse_count>4:errors.append("LEFT_PULSES_EXCEEDED");break
                    transition("left_pulse",f,s)
            elif stage=="up_pulse":
                dy=s["player_y"]-47
                if 46<=s["player_y"]<=49:
                    transition("right_pulse",f,s)
                else:
                    if s["player_x"]>70:errors.append("DANGEROUS_X_DURING_UP");break
                    name="Up" if dy>0 else "Down"
                    duration=max(.05,min(.59,abs(dy)/75.0))
                    settled_f=pulse(name,duration,f,s)
                    transition("up_settle",f,s)
            elif stage=="up_settle":
                if f>=settled_f:
                    note(f,"pulse_result",s,{"y":s["player_y"],"goal_y":47})
                    if pulse_count>8:errors.append("UP_PULSES_EXCEEDED");break
                    transition("up_pulse",f,s)
            elif stage=="right_pulse":
                if s["attack_dir"]==1:
                    if not (64<=s["player_x"]<=71 and 46<=s["player_y"]<=53):
                        errors.append(f"UNSAFE_AIM_COORDS_{s['player_x']}_{s['player_y']}")
                        break
                    position_confirmed=True
                    note(f,"position_confirmed",s,{"x":s["player_x"],"y":s["player_y"],"aim":1})
                    key("space",True,f);fire_f=f
                    transition("fire",f,s)
                else:
                    # Just a few pixels to change orientation; do not approach tip.
                    settled_f=pulse("Right",.038,f,s)
                    transition("right_settle",f,s)
            elif stage=="right_settle":
                if f>=settled_f:
                    note(f,"pulse_result",s,{"right_aim":s["attack_dir"],"x":s["player_x"]})
                    if pulse_count>11:errors.append("RIGHT_AIM_NOT_REACHED");break
                    transition("right_pulse",f,s)
            elif stage=="fire":
                key("space",True,f)
                if f-fire_f>650:
                    errors.append("NO_VINE_CUT_WITHIN_650_NATIVE_FRAMES");break
                if f-fire_f>90 and first_swing is None:
                    errors.append("FIRE_NOT_RECOGNIZED");break
                if f%100==0:
                    note(f,"observation",s,{"top_tip":s["tip_row0"],
                         "root":root(s),"map_row0":s["vine_map_01"],
                         "SwingHit":s["swing_hit"],"player_x":s["player_x"],
                         "player_y":s["player_y"],"hp":[s["hp0"],s["hp1"]]})
            if pulse_count>14:errors.append("OVER_14_KEY_PULSES");break
    if errors:note(f_last,"failure",last[1] if last else None,errors)
finally:
    release(f_last)
    csvhandle.close()

report={"status":"CUT_OBSERVED" if cut else "NEEDS_REVIEW",
 "vine_cut":cut,"attempts":attempt,"resets":resets,"native_frames":f_last,
 "root_seen_frames":root_seen,"first_swing_frame":first_swing,
 "correct_position_confirmed":position_confirmed,
 "pulse_count":pulse_count,"errors":errors,"events":events,
 "method":"Timed X11 key pulses, >=95 native frames settle after each; actual unchanged NTSC F6 game; no RAM writes"}
(out/"vine-controller-results.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","vine_cut","native_frames","root_seen_frames","first_swing_frame","correct_position_confirmed","pulse_count","errors")},indent=2),flush=True)
if not cut:sys.exit(2)
