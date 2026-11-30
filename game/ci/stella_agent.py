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
start=time.monotonic();dead_at=None;reset_at=-100;target_index=0
waypoints=[(114,55),(114,125),(36,125),(36,55),(76,90)]
with open(out,'w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['seconds','frame','scanlines','keys','player_x','player_y','hp0','hp1','captured','dead'])
    try:
        while time.monotonic()-start<float(os.environ.get('CABIN_SECONDS','300')):
            state=last()
            if not state:time.sleep(.05);continue
            n,sc,r=state;elapsed=time.monotonic()-start
            x,y=val(r,'PlayerX'),val(r,'PlayerY')
            hp=[val(r,'HP',i) for i in range(2)]
            dead=val(r,'Dead'); captured=val(r,'Captured')
            if dead:
                if dead_at is None:dead_at=elapsed
                new={'F2'} if elapsed-dead_at>.65 and elapsed-reset_at>.8 else set()
                if 'F2' in new:reset_at=elapsed
            elif captured:
                dead_at=None
                new={'space'} if int(elapsed*7)%2==0 else set()
            else:
                dead_at=None
                new=set()
                mons=[(val(r,'MonsterX',i)-x,val(r,'MonsterY',i)-y) for i in range(2) if hp[i]]
                nearest=min(mons,key=lambda p:abs(p[0])+abs(p[1]),default=(100,100))
                dx,dy=nearest
                if abs(dx)+abs(dy)<25:
                    # Aim toward attack reach, then retreat during held-fire cycle.
                    if abs(dx)+abs(dy)<11 or int(elapsed*6)%3==0:dx,dy=-dx,-dy
                    if abs(dx)>abs(dy):new.add('Right' if dx>0 else 'Left')
                    else:new.add('Down' if dy>0 else 'Up')
                    new.add('space')
                else:
                    tx,ty=waypoints[target_index]
                    if abs(tx-x)+abs(ty-y)<8:target_index=(target_index+1)%len(waypoints);tx,ty=waypoints[target_index]
                    if abs(tx-x)>3:new.add('Right' if tx>x else 'Left')
                    if abs(ty-y)>3:new.add('Down' if ty>y else 'Up')
                    if int(elapsed*3)%2==0:new.add('space')
            apply(new);writer.writerow([round(elapsed,3),n,sc,'+'.join(sorted(new)),x,y,*hp,captured,dead]);f.flush()
            time.sleep(.08)
    finally:apply(set())
