"""Real X11 joystick/FIRE/console reset test, state-guided from read-only telemetry."""
import os,sys,time,subprocess,re,csv,json
from pathlib import Path
trace,sym,win,out=map(str,sys.argv[1:5])
symbols={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
keys=set()
def send(k,down):
    subprocess.run(['xdotool','keydown' if down else 'keyup',k],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def apply(new):
    global keys
    for k in sorted(keys-new):send(k,False)
    for k in sorted(new-keys):send(k,True)
    keys=new
def val(r,n,i=0):return r[symbols[n]+i]
def last():
    try:
        with open(trace,'rb') as f:
            f.seek(0,2); f.seek(max(0,f.tell()-16384)); data=f.read()
        lines=[l for l in data.splitlines() if l.startswith(b'CABIN_FRAME,') and len(l.split(b',')[-1])==256]
        if not lines:return None
        _,n,sc,hexram=lines[-1].split(b',')
        return int(n),int(sc),bytes.fromhex(hexram.decode())
    except (OSError,ValueError):return None
subprocess.run(['xdotool','windowfocus',win],check=False)
import random
profiles=['rookie','aggressive','defensive','door_keeper','vine_cutter','hold_fire','panic','corner_exploit','input_fuzzer','idle_freeze']
rng=random.Random(20261130)
start=time.monotonic()
duration=float(os.environ.get('CABIN_SECONDS','300'))
phase_seconds=duration/len(profiles)
phase=-1
dead_at=None
reset_at=-100
waypoints=[(110,55),(110,125),(36,125),(36,55),(76,90)]
wp=0
def steer(dx,dy,diag=True):
    k=set()
    if abs(dx)>3 and (diag or abs(dx)>=abs(dy)):k.add('Right' if dx>0 else 'Left')
    if abs(dy)>3 and (diag or abs(dy)>abs(dx)):k.add('Down' if dy>0 else 'Up')
    return k
with open(out,'w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['seconds','frame','scanlines','keys','player_x','player_y','hp0','hp1','captured','dead','profile'])
    try:
        while time.monotonic()-start<duration:
            s=last()
            if not s:time.sleep(.05);continue
            n,sc,r=s
            elapsed=time.monotonic()-start
            p=min(len(profiles)-1,int(elapsed//phase_seconds))
            name=profiles[p]
            t=elapsed-p*phase_seconds
            x,y=val(r,'PlayerX'),val(r,'PlayerY')
            hp=[val(r,'HP',i) for i in range(2)]
            dead=val(r,'Dead')
            captured=val(r,'Captured')
            mons=[(val(r,'MonsterX',i)-x,val(r,'MonsterY',i)-y) for i in range(2) if hp[i]]
            dx,dy=min(mons,key=lambda q:abs(q[0])+abs(q[1]),default=(0,0))
            if p!=phase:
                phase=p;dead_at=None;reset_at=-100;wp=0;apply(set())
            if t<.25:
                new={'F2'}
            elif dead:
                if dead_at is None:dead_at=elapsed
                hold=4 if name=='idle_freeze' else .8
                if elapsed-dead_at<hold:
                    new={'space'} if name in ('idle_freeze','hold_fire','panic') else set()
                elif elapsed-reset_at>1.0:
                    new={'F2'};reset_at=elapsed
                elif 'F2' in keys and elapsed-reset_at<.15:
                    new={'F2'}
                else:new=set()
            else:
                dead_at=None
                if name=='idle_freeze':new=set()
                elif name=='input_fuzzer':
                    new={k for k in ['Left','Right','Up','Down','space'] if rng.random()<.4}
                elif name=='panic':
                    new={rng.choice(['Left','Right','Up','Down'])}
                    if rng.random()<.7:new.add('space')
                elif name=='hold_fire':
                    new=steer(*((dx,dy) if mons else (76-x,90-y)),False)|{'space'}
                elif captured:
                    new={'space'} if int(t*8)%2==0 else set()
                elif name=='aggressive':
                    new=steer(dx,dy,False)|{'space'} if mons else steer(76-x,90-y)|{'space'}
                elif name=='defensive':
                    new=steer(-dx,-dy) if mons and abs(dx)+abs(dy)<45 else steer(76-x,90-y)
                    if mons and abs(dx)+abs(dy)<18 and int(t*5)%2==0:new.add('space')
                elif name=='door_keeper':
                    tx,ty=[(18,90),(140,90),(76,90)][int(t//5)%3]
                    new=steer(tx-x,ty-y)
                    if mons and abs(dx)+abs(dy)<25:new=steer(dx,dy,False)|{'space'}
                elif name=='vine_cutter':
                    tx,ty=[(76,40),(105,55),(76,140),(48,125)][int(t//4)%4]
                    new=steer(tx-x,ty-y)|{'space'}
                elif name=='corner_exploit':
                    tx,ty=[(18,40),(140,40),(140,140),(18,140)][int(t//7)%4]
                    new=steer(tx-x,ty-y)|{'space'}
                else:
                    tx,ty=waypoints[wp]
                    if abs(tx-x)+abs(ty-y)<8:
                        wp=(wp+1)%len(waypoints);tx,ty=waypoints[wp]
                    new=steer(tx-x,ty-y)
                    if int(t*2)%3==0:new.add('space')
            apply(new)
            writer.writerow([round(elapsed,3),n,sc,'+'.join(sorted(new)),x,y,*hp,captured,dead,name]);f.flush()
            time.sleep(.08)
    finally:apply(set())
