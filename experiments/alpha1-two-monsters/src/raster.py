#!/usr/bin/env python3
"""Shared timing primitives from own PoC2A, used only by PoC2B. Not a gameplay renderer.
A = specialised fixed zones; paired lines inside door band.
C = same fixed zones + small RAM-prepared PF1/colour event data in door band.
"""
from pathlib import Path
import json,functools,math
from PIL import Image
R=Path(__file__).resolve().parents[1]
PAL={0:(0,0,0),0x22:(134,61,11),0x24:(153,87,24),0x2a:(205,155,62),0xc6:(61,151,60),0xce:(134,253,133)}
DEADLINE_ROWS={}
REG={'GRP0':27,'PF0':13,'PF1':14,'PF2':15,'COLUPF':8,'COLUBK':9,'ENAM1':30,'VBLANK':1}
def pad(n):
 assert n>=0 and n!=1,n
 return (['        bit $80'] if n%2 else [])+['        nop']*((n-(3 if n%2 else 0))//2)
def encode(c):
 a=[]
 for off in (0,20):
  b=[v is not None for v in c[off:off+20]]
  a += [sum(b[i]<<(i+4) for i in range(4)),sum(b[i+4]<<(7-i) for i in range(8)),sum(b[i+12]<<i for i in range(8))]
 return a

def plan(c,y,kind,eventmap,blank_colour=0x22,keep_colour=False):
 vals=encode(c);names=['PF0','PF1','PF2']*2
 windows=[(5,21),(5,26),(5,37),(30,48),(41,53),(51,64)]
 tasks=[]
 def add(reg,v,lo,hi,slot=None):
  addr=eventmap.get(slot) if 87<=y<=104 else None
  tasks.append((reg,v,lo,hi,addr,(7 if isinstance(addr,str) else 6) if addr is not None else 5))
 for i,(v,(lo,hi)) in enumerate(zip(vals,windows)):
  slot=(('upper' if y<91 else 'lower' if y>=101 else 'pre_tip' if y<94 else 'middle')+('_L' if i==1 else '_R' if i==4 else '_P2R')) if i in [1,4,5] else None
  add(names[i],v,lo,hi,slot)
 tasks.append(('GRP0',0,7,29,'(GirlPtr),y',8))
 if 38<=y<=154: tasks.append(('OBJECT',0,6,6,'prefetched',6))
 if y==0:add('VBLANK',0,5,21)
 prev=None;lastx=-4
 for x,v in [(i*4,v) for i,v in enumerate(c) if v is not None]:
  if v!=prev:
   lo=5 if prev is None else math.ceil((68+lastx+4)/3)+1
   hi=math.floor((68+x)/3)-1
   if not keep_colour:add('COLUPF',v,lo,hi,'colour_'+str(v))
   prev=v
  lastx=x
 if prev is None:add('COLUPF',blank_colour,5,21)
 if 26<=y<=34 or 156<=y<=164:
  add('COLUBK',0,31,45);add('COLUBK',0x2a,54,68)
 @functools.lru_cache(None)
 def solve(t,mask):
  if not mask:return ()
  if any(tasks[i][3]<t+tasks[i][5] for i in range(len(tasks)) if mask>>i&1):return None
  for i in sorted([i for i in range(len(tasks)) if mask>>i&1],key=lambda i:tasks[i][3]):
   reg,v,lo,hi,addr,cost=tasks[i]
   for end in range(max(t+cost,lo),min(hi,52 if 37<=y<=153 else 67)+1):
    d=end-t-cost
    if d==1:continue
    tail=solve(end,mask^(1<<i))
    if tail is not None:return ((reg,v,end,d,addr),)+tail
  return None
 DEADLINE_ROWS[y]=[{'register':t[0],'value':t[1],'earliest_end':t[2],'latest_end':t[3],'RAM_source':t[4],'load_store_cycles':t[5]} for t in tasks]
 s=solve(0,(1<<len(tasks))-1)
 if s is None:raise RuntimeError(('NO SCHEDULE',kind,y,tasks))
 return s
