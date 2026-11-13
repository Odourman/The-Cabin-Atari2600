#!/usr/bin/env python3
"""Autonomous joystick-only Atari 2600 gameplay through real Stella/X11.

Observes read-only RAM telemetry logged by a throwaway, instrumented Stella
build. Does not write emulated memory, ROM or game logic. Sends real F2 RESET
whenever the game reports Dead=1; never stops video recording.
"""
import csv
import subprocess
import sys
import time
from pathlib import Path

trace = Path(sys.argv[1])
win = sys.argv[2]
out = Path(sys.argv[3])
t0 = time.monotonic()
round_frame = 0
round_index = 0
dead_seen = False
last_frame = -1
last_reset = -10000
direction = None
fire_is_down = False
last_changed = -100
lastx = None
lasty = None
events = out.open("w", newline="", buffering=1)
writer = csv.writer(events)
writer.writerow(["wall_s", "tia_frame", "action", "player_x", "player_y", "monster0_hp", "monster1_hp", "comment"])
def key(action, name):
    if name:
        subprocess.run(["xdotool", action, "--clearmodifiers", name], timeout=3,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
def send(direction_new, fire, frame, x, y, hp0, hp1, note):
    global direction, fire_is_down, last_changed
    if direction_new != direction and frame-last_changed >= 5:
        key("keyup", direction)
        key("keydown", direction_new)
        direction = direction_new
        last_changed = frame
        writer.writerow([round(time.monotonic()-t0,3), frame, "direction:"+str(direction), x, y, hp0, hp1, note])
    if fire != fire_is_down:
        key("keydown" if fire else "keyup", "space")
        fire_is_down = fire
        writer.writerow([round(time.monotonic()-t0,3), frame, "fire:"+str(fire), x, y, hp0, hp1, note])
def newest(prefix, lines):
    return next((ln for ln in reversed(lines) if ln.startswith(prefix)), None)
def tail_lines(path):
    with path.open("rb") as f:
        f.seek(0, 2)
        n = f.tell()
        f.seek(max(0,n-16000))
        chunk = f.read().decode("utf-8",errors="replace")
        return chunk.splitlines()[-100:]
try:
    # Controller runs for the video length plus a brief startup margin.
    while time.monotonic()-t0 < 325:
        if not trace.exists():
            time.sleep(.05); continue
        try:
            lines = tail_lines(trace)
            a = newest("THECABIN_FRAME_STATE,", lines)
            b = newest("THECABIN_MAINVI_MONSTER_FRAME,", lines)
            c = newest("THECABIN_ACTION_STATE,", lines)
            if not a or not b:
                time.sleep(.04); continue
            s = [int(i) for i in a.split(",")[1:]]
            m = [int(i) for i in b.split(",")[1:]]
            if len(s)!=15 or len(m)!=8:
                time.sleep(.04);continue
            frame=s[0]
            if abs(frame-m[0])>2 or frame<=last_frame:
                time.sleep(.04);continue
            dead,tick,swing,prevfire,px,py,hp0,hp1,timer0,timer1,phase,tip0,tip1,captured=s[1:]
            mx0,mx1,my0,my1,mhp0,mhp1,girlmask=m[1:]
            doors=None
            if c:
                d=[int(i) for i in c.split(",")[1:]]
                if len(d)==7 and abs(d[0]-frame)<=2:
                    doors=(d[1], d[2])
        except (OSError,ValueError,IndexError):
            time.sleep(.05); continue
        last_frame=frame
        if dead:
            dead_seen = True
            if frame-last_reset>40:
                send(None,False,frame,px,py,hp0,hp1,"death:release controls")
                # F2 must be held across several actual emulation frames.
                # A brief xdotool key pulse was often missed in the first run.
                key("keydown","F2")
                time.sleep(.45)
                key("keyup","F2")
                writer.writerow([round(time.monotonic()-t0,3),frame,"RESET_F2_HELD",px,py,hp0,hp1,"Dead>0, actual F2 held 450ms"])
                last_reset=frame
            time.sleep(.05)
            continue
        if dead_seen:
            round_index += 1
            round_frame = frame
            dead_seen = False
            writer.writerow([round(time.monotonic()-t0,3),frame,"RESET_CONFIRMED",px,py,hp0,hp1,"Actual emulated Dead returned to zero"])
        since=frame-round_frame
        # Plan a continuous loop that explicitly attempts BOTH doors, BOTH
        # rank regions and combat. Monster pursuit takes priority while active.
        mode=((since//180)+round_index*2)%8
        planned=[
          (28,90,"left-door"), (80,56,"upper-vine"), (124,90,"right-door"),
          (80,126,"lower-vine"), (28,90,"left-door"), (124,90,"right-door"),
          (80,56,"upper-vine"), (80,126,"lower-vine")
        ]
        targetx,targety,purpose=planned[mode]
        living=[]
        if hp0:living.append((mx0,my0,0))
        if hp1:living.append((mx1,my1,1))
        # Chase live monsters on the even patrol stages; otherwise go for doors/vines.
        fighting=bool(living and mode in (0,2,4,5))
        if fighting:
            tx,ty,monsterid=min(living,key=lambda q:abs(px-q[0])+abs(py-q[1]))
            # Stand slightly away from the creature so the axe reaches it
            # before its body touches the girl.
            if abs(px-tx)>=abs(py-ty):
                targetx=max(28,min(124,tx+(-14 if px<tx else 14)))
                targety=ty
            else:
                targetx=tx
                targety=max(46,min(134,ty+(-16 if py<ty else 16)))
            purpose="attack-monster"+str(monsterid)
        dx=targetx-px; dy=targety-py
        if abs(dx)>3 or abs(dy)>3:
            if abs(dx)>abs(dy)*1.1:
                desired="Right" if dx>0 else "Left"
            else:
                desired="Down" if dy>0 else "Up"
        elif fighting:
            tx,ty,_=min(living,key=lambda q:abs(px-q[0])+abs(py-q[1]))
            if abs(px-tx)>=abs(py-ty):
                desired="Right" if px<tx else "Left"
            else:
                desired="Down" if py<ty else "Up"
        else:
            # At target: stop walking and swing into the target area.
            desired=None
        # Space held causes repeat axe swings; every 30 frames insert brief
        # fire release to exercise the distinct button-press mechanic as well.
        near_vine=purpose.endswith("vine") and abs(dx)<20 and abs(dy)<25
        fire=fighting or near_vine or (bool(living) and abs(dx)+abs(dy)<26)
        if fire and (frame%35)<3:
            fire=False
        send(desired,fire,frame,px,py,hp0,hp1,purpose)
        lastx,lasty=px,py
        time.sleep(.05)
finally:
    key("keyup",direction)
    key("keyup","space")
    events.close()
    print("Stopped joystick controller after",round(time.monotonic()-t0,2),
          "seconds, last TIA frame",last_frame,flush=True)
