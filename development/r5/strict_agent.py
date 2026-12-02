"""Ordinary X11 joystick schedule, same for baseline and candidate; no POKE."""
import os,sys,time,subprocess,csv,re
from pathlib import Path
trace,sym,win,out=sys.argv[1:5]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
keys=set()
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
directions=[{'Right'},{'Left'},{'Down'},{'Up'},{'Right','Down'},{'Right','Up'},{'Left','Down'},{'Left','Up'}]
subprocess.run(['xdotool','windowfocus',win],check=False)
subprocess.run(['xdotool','key','F6'],check=True)
last_n=-1
with open(out,'w',newline='') as f:
    w=csv.writer(f);w.writerow(['frame','scheduled_direction','stage','keys','latched_fire','x','y','xf','yf','walk','swing','dead'])
    try:
        while last_n<int(os.getenv('CABIN_STOP_FRAME','1430')):
            st=last()
            if not st:time.sleep(.006);continue
            n,sc,r=st
            if n==last_n:time.sleep(.003);continue
            last_n=n;rel=n-240;seg=rel//140;phase=rel%140
            k=set();label='neutral'
            if 0<=seg<8:
                if phase<16:k={'F2'};label='reset'
                elif phase<30:label='settle'
                elif phase<102:k=directions[seg]|{'space'};label='hold'
                elif phase<130:k=directions[seg];label='release'
            apply(k)
            w.writerow([n,seg,label,'+'.join(sorted(k)),int(not(r[S['Input']]&128)),*[r[S[z]] for z in ('GirlX','GirlY','XFrac','YFrac','Walk','Swing','Dead')]]);f.flush()
            time.sleep(.003)
    finally:apply(set())
