#!/usr/bin/env python3
"""MAIN VI v2: actual-keypress Atari 2600 test player; no synthetic game state.
Targets vine root early, then first monster, then its open door.
Each action is independently checked against native RAM/TIA video telemetry.
Automatic F2 resets on death. Preserves every unsuccessful attempt in video.
"""
from pathlib import Path
from mainvi_video_state_fields import NAMES
import time,sys,json,csv,subprocess

log=Path(sys.argv[1]);out=Path(sys.argv[2]);duration=float(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
held=set();direction=None;dir_started=0.0;pause_until=0.0
last_frame=-1;latest=None;previous=None
attempt=1;first_door=None;reset_pending=False;reset_sent=-9999;death_at=None
vine_cut=False;monster_hit=False;door_closed=False;killed_door=None
stats={"vine_cut":0,"monster_hit":0,"door_closed":0,"death":0,"reset":0,"captured":0}
start=time.monotonic();done_at=None;mode="initial"
events=[]

audit=(out/"controller-actions.csv").open("w",newline="")
writer=csv.writer(audit);writer.writerow(["seconds","frame","attempt","event","mode","x","y","details"]);audit.flush()
def xcmd(action,key):
    # Preserve actual key press/release audit; no emulator memory writes.
    print("INPUT",round(time.monotonic()-start,3),action,key,flush=True)
    subprocess.run(["xdotool",action,key],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=1.5,check=False)
def emit(f,name,s,details=""):
    obj={"frame":f,"attempt":attempt,"type":name,"mode":mode,"detail":str(details)}
    events.append(obj)
    writer.writerow([round(time.monotonic()-start,3),f,attempt,name,mode,s.get("player_x"),s.get("player_y"),str(details)])
    audit.flush()
    if name not in ("direction",):print(json.dumps(obj),flush=True)
def kfire(v):
    key="space"
    if v and key not in held:xcmd("keydown",key);held.add(key)
    if not v and key in held:xcmd("keyup",key);held.remove(key)
def go(desired,now,short=False):
    """Wall-clock bounded directional pulses, never let stale RAM snapshots overshoot."""
    global direction,dir_started,pause_until
    max_hold=.13 if short else .22
    if direction:
        if desired!=direction or now-dir_started>=max_hold:
            xcmd("keyup",direction);held.discard(direction)
            direction=None;pause_until=now+(.06 if short else .045)
    if desired and direction is None and now>=pause_until:
        xcmd("keydown",desired);held.add(desired);direction=desired;dir_started=now
def neutral():
    global direction,pause_until
    for k in list(held):
        xcmd("keyup",k);held.discard(k)
    direction=None;pause_until=time.monotonic()+.06
def snapshot(line):
    try:
        values=[int(x) for x in line.rstrip().split(",")[1:]]
        if len(values)==len(NAMES)+1:return values[0],dict(zip(NAMES,values[1:]))
    except ValueError:pass
    return None,None

def observed(old,s,f):
    global vine_cut,monster_hit,door_closed,killed_door
    if old is None:return
    if old["dead"]==0 and s["dead"]!=0:
        stats["death"]+=1;emit(f,"death",s,"character defeated")
    if old["captured"]==0 and s["captured"]!=0:
        stats["captured"]+=1;emit(f,"captured",s,"vine capture")
    if old["dead"] or s["dead"]:return
    for i in range(2):
        hp0,hp1=old[f"hp{i}"],s[f"hp{i}"]
        if hp0>hp1 and (s["swing_hit"] or old["swing"] or s["swing"]):
            monster_hit=True;stats["monster_hit"]+=1
            emit(f,"monster_hit",s,f"monster={i}, HP {hp0} -> {hp1}")
            if hp1==0:
                killed_door=i
                emit(f,"monster_killed",s,f"monster={i}")
        if old[f"door_open{i}"]==1 and s[f"door_open{i}"]==0 and (
            76<=s["player_y"]<105 and abs(s["player_x"]-(28 if i==0 else 124))<2
        ):
            door_closed=True;stats["door_closed"]+=1
            emit(f,"door_closed",s,f"door={i}")
        before=old[f"cut_cell{i}"];after=s[f"cut_cell{i}"]
        mapbefore=sum(old[f"vine_map_{k:02d}"].bit_count() for k in range(30))
        mapafter=sum(s[f"vine_map_{k:02d}"].bit_count() for k in range(30))
        prevrow=old[f"tip_row{i}"];newrow=s[f"tip_row{i}"]
        rootward=prevrow!=255 and (
             newrow==255 or (newrow<prevrow if i==0 else newrow>prevrow)
        )
        real_cut=(before==255 and after!=255 and (s["swing_hit"] or s["swing"] or old["swing"])) or (
            rootward and mapafter<mapbefore and s["swing_hit"]==1 and s["captured"]==0
        )
        if real_cut:
            vine_cut=True;stats["vine_cut"]+=1
            emit(f,"vine_cut",s,f"vine={i}; row {prevrow}->{newrow}; map bits {mapbefore}->{mapafter}")

def select_goal(s):
    if not vine_cut:return "vine"
    if killed_door is not None and not door_closed and s[f"door_open{killed_door}"]==1:
        return "door"
    if not monster_hit or not door_closed:return "monster"
    return "complete"

def drive(s,f,goal):
    """Return desired direction, FIRE. User's real ROM makes all decisions."""
    x,y=s["player_x"],s["player_y"]
    if s["captured"]:
        # Only separate fresh presses count, then the real ROM can free the girl.
        return None,(f%20)<5
    if goal=="vine":
        # Bottom window root occupies x80..83, y138..145.
        # Stand at (76,124): a DOWN axe spans x78..85,y136..143,
        # but the girl's collision box is safely separated from the tip.
        if x<74:return "Right",False
        if x>78:return "Left",False
        if y<122:return "Down",False
        if y>125:return "Up",False
        if s["attack_dir"]!=3:return "Down",True
        return None,True
    if goal=="monster":
        # Camp on the initial centerline and face the first (randomly chosen)
        # door. Holding FIRE swings automatically every 16 frames. Monster
        # must approach the axe AABB before the body collision occurs.
        if y>93:return "Up",False
        if y<87:return "Down",False
        # Do not re-centre during aiming: that would reverse the axe direction.
        candidates=[i for i in range(2) if s[f"hp{i}"]>0]
        target=(min(candidates,key=lambda i:abs((s[f"monster_x{i}"])-x)) if candidates else first_door)
        if target is None:return None,True
        # If monster crosses to the other side, face it.
        ex=s[f"monster_x{target}"] if candidates else (28 if target==0 else 124)
        side=1 if ex>=x else 0
        if s["attack_dir"]!=side:return "Right" if side==1 else "Left",True
        return None,True
    if goal=="door":
        # Close an actual OPEN door whose monster has already been killed.
        # No fake door status is written by the bot.
        i=killed_door
        if i is None:
            opened=[j for j in range(2) if s[f"door_open{j}"]]
            i=opened[0] if opened else None
        if i is None:return None,False
        target=28 if i==0 else 124
        # Keep y≈90 while crossing. The killed monster no longer occupies it.
        if y>94:return "Up",False
        if y<86:return "Down",False
        if abs(x-target)>1:return "Left" if x>target else "Right",False
        return None,False
    return None,False

try:
    with log.open("r",errors="replace") as inp:
        while time.monotonic()-start<duration:
            line=inp.readline()
            if not line:
                time.sleep(.02);continue
            if not line.startswith("THECABIN_VIDEO_STATE,"):continue
            f,s=snapshot(line)
            if s is None or f<=last_frame:continue
            if f==1:emit(f,"cold_start",s,"read-only native Stella")
            # Always process ALL RAM transitions, even between control samples.
            if not reset_pending:observed(previous,s,f)
            previous=s
            last_frame=f
            if reset_pending:
                neutral()
                if s["dead"]==0 and s["player_x"]==76 and s["player_y"]==90 and s["tick"]<25:
                    reset_pending=False
                    first_door=None;killed_door=None
                    attempt+=1;death_at=None
                    emit(f,"reset_confirmed",s,"real console F2 reset")
                elif f-reset_sent>65:
                    # Re-press F2 if a previous pulse did not enter Stella.
                    xcmd("keydown","F2");time.sleep(.10);xcmd("keyup","F2")
                    reset_sent=f
                continue
            if s["dead"]:
                neutral()
                if death_at is None:death_at=f
                # Preserve about half a second of on-screen death, then retry.
                if f-death_at>=32:
                    xcmd("keydown","F2");time.sleep(.12);xcmd("keyup","F2")
                    stats["reset"]+=1
                    reset_pending=True;reset_sent=f
                    emit(f,"reset_key",s,"F2 pressed, no RAM write")
                continue
            death_at=None
            if first_door is None and s["hp0"]==0 and s["hp1"]==0:
                first_door=0 if s["door_timer0"]<s["door_timer1"] else 1
                emit(f,"first_door_selected",s,str(first_door))
            elif first_door is None:
                first_door=0 if s["hp0"]>0 else 1
            wanted=select_goal(s)
            if wanted!=mode:
                mode=wanted;emit(f,"goal",s,wanted);neutral()
            if wanted=="complete":
                neutral()
                if done_at is None:done_at=time.monotonic();emit(f,"all_three_confirmed",s,str(stats))
                if time.monotonic()-done_at>4:break
                continue
            if f%3!=0:continue
            direction,fire=drive(s,f,wanted)
            if fire:kfire(True)
            else:kfire(False)
            # When close to a precise vine/door position, use short 35ms pulses.
            short=(wanted=="vine" and abs(s["player_y"]-124)<=10) or (
                wanted=="door" and killed_door is not None and
                abs(s["player_x"]-(28 if killed_door==0 else 124))<12)
            go(direction,time.monotonic(),short)
finally:
    neutral()
    audit.close()
    summary={
      "status":"ALL_THREE_OBSERVED" if all(stats[k]>0 for k in ("vine_cut","monster_hit","door_closed")) else "PARTIAL_NEEDS_REVIEW",
      "counts":stats,"attempts":attempt,"last_frame":last_frame,
      "events":events,
      "provenance":"real unmodified F6 ROM in Stella; actual X11 inputs; only read-only RIOT/TIA telemetry",
      "notes":["Monster hit = HP reduction while the axe swings","Vine cut = authentic CutCell or cell-map loss with SwingHit and tip retract",
               "Door close = DoorOpen 1->0 at door player coordinates","Natural F2 resets are logged"]
    }
    (out/"controller-results.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps({k:summary[k] for k in ("status","counts","attempts","last_frame")},indent=2),flush=True)
