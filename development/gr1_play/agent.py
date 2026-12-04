"""Ordinary X11 input; state feedback is read only, host pacing 1x."""
import os,sys,time,subprocess,re,csv,json,random
from pathlib import Path
from policy import choose
trace,sym,win,out=sys.argv[1:5]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
paths=json.loads(Path('fullgame/catalog.json').read_text())['paths']
keys=set();rng=random.Random(int(os.environ.get('SEED','17')))
def apply(new):
    global keys
    cmd=['xdotool']
    if keys-new:cmd+=['keyup','--delay','0']+sorted(keys-new)
    if new-keys:cmd+=['keydown','--delay','0']+sorted(new-keys)
    if len(cmd)>1:subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    keys=new
def last():
    try:
        with open(trace,'rb') as f:
            f.seek(0,2);f.seek(max(0,f.tell()-65536));d=f.read()
        l=[l for l in d.splitlines() if l.startswith(b'CABIN_FRAME,') and len(l.split(b',')[-1])==256][-1]
        n,sc,h=l.split(b',')[1:];return int(n),int(sc),bytes.fromhex(h.decode())
    except (OSError,ValueError,IndexError):return None
joy={15:set(),7:{'Right'},11:{'Left'},13:{'Down'},14:{'Up'},5:{'Right','Down'},6:{'Right','Up'},9:{'Left','Down'},10:{'Left','Up'}}
subprocess.run(['xdotool','windowfocus',win],check=False)
subprocess.run(['xdotool','key','F5' if os.environ['DIFFICULTY']=='A' else 'F6'],check=True)
subprocess.run(['xdotool','keydown','F2'],check=True);time.sleep(.12);subprocess.run(['xdotool','keyup','F2'],check=True)
n=-1;dead_at=None;reset_end=0;last_time=time.monotonic();profile=os.environ['PROFILE']
with open(out,'w',newline='') as f:
    w=csv.writer(f);w.writerow(['frame','scanlines','keys','profile','difficulty','x','y','hp0','hp1','door0','door1','dead','minute','second'])
    try:
        while n<int(os.environ['CABIN_STOP_FRAME']):
            assert time.monotonic()-last_time<20,'no new emulator frame for 20s'
            st=last()
            if not st or st[0]==n:time.sleep(.003);continue
            n,sc,r=st;last_time=time.monotonic()
            def v(k,i=0):return r[S[k]+i]
            if profile=='adversarial' and not v('Dead') and n%997==500:
                reset_end=n+8
            if v('Dead'):
                if dead_at is None:dead_at=n
                # Fresh FIRE only after the actual result release latch.
                k={'space'} if v('Dead')>=72 and not v('PrevFire') and n-dead_at>=82 else set()
            elif n<reset_end:k={'F2'}
            else:
                dead_at=None;active_profile=['door','combat','balanced','evasion','vine'][min(4,n//1200)] if profile=='varied' else profile
                j,fire=choose(v,paths,active_profile,n,rng);k=set(joy[j])
                if fire:k.add('space')
            apply(k);w.writerow([n,sc,'+'.join(sorted(k)),profile,os.environ['DIFFICULTY'],v('GirlX'),v('GirlY'),v('HP'),v('HP',1),v('DoorOpen'),v('DoorOpen',1),v('Dead'),v('MinBin'),v('SecBin')]);f.flush()
    finally:apply(set())
