#!/usr/bin/env python3
"""Autonomous REAL joystick input in a naturally running Stella game.
No RIOT memory writes, no artificial HP/death state. Log exact commanded keys.
Keep girl away from monsters just long enough to observe both arrivals.
"""
import sys,time,re,subprocess,csv
from pathlib import Path

log=Path(sys.argv[1])
win=sys.argv[2]
out=Path(sys.argv[3])
current=None
lastframe=-1
lastswitch=-100
lastx,lasty=None,None
stuck=0
ncommands=0
first_door=None
start=time.monotonic()

events=out.open("w",newline="")
writer=csv.writer(events)
writer.writerow(["frame","keydown_direction","player_x","player_y","hp0","hp1"])
events.flush()

def key(action,which):
    if which:
        subprocess.run(["xdotool",action,which],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=2,check=False)
try:
    while time.monotonic()-start<45:
        if not log.exists():
            time.sleep(.05);continue
        # A complete log scan at 50ms intervals stays small for a 15s capture.
        lines=log.read_text(errors="replace").splitlines()[-36:]
        stat=next((s for s in reversed(lines) if s.startswith("THECABIN_FRAME_STATE,")),None)
        mobs=next((s for s in reversed(lines) if s.startswith("THECABIN_MAINVI_MONSTER_FRAME,")),None)
        if not stat or not mobs:
            time.sleep(.05);continue
        try:
            a=[int(n) for n in stat.split(",")[1:]]
            m=[int(n) for n in mobs.split(",")[1:]]
            if len(a)!=15 or len(m)!=8:time.sleep(.03);continue
            f=a[0]
            if abs(f-m[0])>2 or f<=lastframe:time.sleep(.04);continue
            dead,tick,swing,fire,px,py,hp0,hp1,timer0,timer1,*_=a[1:]
            mx0,mx1,my0,my1,mhp0,mhp1,mask=m[1:]
        except (ValueError,IndexError):
            time.sleep(.04);continue
        if f>=700 or dead:
            print("controller_exit",{"frame":f,"dead":dead,"hp0":hp0,"hp1":hp1},flush=True)
            break
        # Latch the original first door. Both timers count down:
        # comparing timer0 against 4 each frame reverses after 16 frames!
        if first_door is None and hp0==hp1==0:
            first_door=0 if timer0<timer1 else 1
        if hp0==hp1==0:
            desired="Right" if first_door==0 else "Left"
        else:
            monsters=[]
            if hp0:monsters.append((mx0,my0))
            if hp1:monsters.append((mx1,my1))
            moves=[("Left",-1,0),("Right",1,0),("Up",0,-1),("Down",0,1)]
            scores=[]
            for direction,dx,dy in moves:
                xx=max(28,min(124,px+15*dx))
                yy=max(46,min(134,py+15*dy))
                if xx==px and yy==py:continue
                # Prefer keeping the moving girl far from all pursuing monsters.
                nearest=min((xx-ex)**2+(yy-ey)**2 for ex,ey in monsters)
                # Avoid walking into window-root / vine growth bands.
                if 67<=xx<=93 and (yy<=85 or yy>=106):nearest-=10000
                # Prefer a moving orbit, not a corner lock or rapid oscillation.
                wall=min(xx-28,124-xx,yy-46,134-yy)
                nearest+= 0.9*min(wall,16)
                if direction==current:nearest+=85
                if stuck>=3 and direction==current:nearest-=1000
                scores.append((nearest,direction))
            desired=max(scores)[1] if scores else ("Down" if current!="Down" else "Up")
        if lastx is not None and (px,py)==(lastx,lasty) and f-lastframe>=3:
            stuck+=1
        elif (px,py)!=(lastx,lasty):
            stuck=0
        if desired!=current and (f-lastswitch>=3 or stuck>=4):
            key("keyup",current)
            key("keydown",desired)
            current=desired
            lastswitch=f
            ncommands+=1
            writer.writerow([f,desired,px,py,hp0,hp1])
            events.flush()
        lastx,lasty=px,py
        lastframe=f
        time.sleep(.05)
finally:
    key("keyup",current)
    events.close()
    print("autoplayer_commands",ncommands,"last_frame",lastframe,flush=True)
