"""Blind native population: reads only frame numbers, never RAM/pixels.
The separate observer may record RAM, actual controller bus input, TIA and PCM."""
import os,sys,time,subprocess,random,csv
from pathlib import Path
trace,sym,win,out=sys.argv[1:5]
seed=int(os.environ.get('SEED','17'));kind=os.environ['PROFILE'];stop=int(os.environ['CABIN_STOP_FRAME'])
joy={15:set(),7:{'Right'},11:{'Left'},13:{'Down'},14:{'Up'},5:{'Right','Down'},6:{'Right','Up'},9:{'Left','Down'},10:{'Left','Up'}}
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
  return int([l.split(b',',2)[1] for l in d.splitlines() if l.startswith(b'CABIN_FRAME,')][-1])
 except (OSError,ValueError,IndexError):return None
subprocess.run(['xdotool','windowfocus',win],check=False)
subprocess.run(['xdotool','key','F5' if os.environ['DIFFICULTY']=='A' else 'F6'],check=True)
n=-1;lasttime=time.monotonic()
with open(out,'w',newline='') as f:
 w=csv.writer(f);w.writerow(['frame','keys','profile','seed'])
 try:
  while n<stop:
   assert time.monotonic()-lasttime<20,'no emulator frame'
   q=last()
   if q is None or q==n:time.sleep(.003);continue
   n=q;lasttime=time.monotonic()
   rng=random.Random(seed*1000003+n//(8 if kind=='switchback' else 24))
   j=rng.choice(list(joy))
   fire=n%120<90 if kind=='hold' else n%7<3 if kind=='switchback' else n%20<3
   k=set(joy[j])
   if fire or n%180<4:k.add('space')
   apply(k);w.writerow([n,'+'.join(sorted(k)),kind,seed]);f.flush()
 finally:apply(set())
