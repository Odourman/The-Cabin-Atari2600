#!/usr/bin/env python3
"""Per-scanline TIA write scheduler. Each task is (register, value, earliest_end, latest_end, RAM source, cycles).
A schedule orders the writes and pads between them so every write lands inside its pixel window."""
import functools,math
PAL={0:(0,0,0),0x22:(134,61,11),0x24:(153,87,24),0x2a:(205,155,62),0xc6:(61,151,60),0xce:(134,253,133)}
DEADLINE_ROWS={}
REG={'GRP0':27,'PF0':13,'PF1':14,'PF2':15,'COLUPF':8,'COLUBK':9,'VBLANK':1,'COLUPF2':8,'ENAM1':0x1e,'COLUP1':0x07}
WINDOWS=[(5,21),(5,26),(5,37),(30,48),(41,53),(51,64)]
NAMES=['PF0','PF1','PF2']*2
def pad(n):
 assert n>=0 and n!=1,n
 return (['        bit $80'] if n%2 else [])+['        nop']*((n-(3 if n%2 else 0))//2)
def encode(c):
 a=[]
 for off in (0,20):
  b=[v is not None for v in c[off:off+20]]
  a += [sum(b[i]<<(i+4) for i in range(4)),sum(b[i+4]<<(7-i) for i in range(8)),sum(b[i+12]<<i for i in range(8))]
 return a

def plan(c,y,ram=None,blank_colour=0x22,keep_colour=False,cap=65,start=0,girl=False,extra=()):
 """ram maps PF register index 0..5 (PF0L,PF1L,PF2L,PF0R,PF1R,PF2R) to a RAM address string."""
 ram=ram or {}
 vals=encode(c)
 tasks=[]
 def add(reg,v,lo,hi,addr=None):
  tasks.append((reg,v,lo,hi,addr,(3 if addr=='REG_A' else 6 if addr=='V3' or addr.startswith('ZP:') else 8 if addr.startswith('MASK:') else 8+2*int(addr.split(':')[-1]) if addr.startswith('ROOT:') else 7) if addr else 5))
 for i,(v,(lo,hi)) in enumerate(zip(vals,WINDOWS)):
  add(NAMES[i],v,lo,hi,ram.get(i))
 if girl:tasks.append(('GRP0',0,7,29,'(GirlPtr),y',8))
 if y==0:add('VBLANK',0,5,21)
 prev=None;lastx=-4
 for x,v in [(i*4,v) for i,v in enumerate(c) if v is not None]:
  if v!=prev:
   lo=5 if prev is None else math.ceil((68+lastx+4)/3)+1
   hi=math.floor((68+x)/3)-1
   if not keep_colour:add('COLUPF',v,lo,hi)
   prev=v
  lastx=x
 if prev is None and not keep_colour:add('COLUPF',blank_colour,5,21)
 if 26<=y<=34 or 156<=y<=164:
  add('COLUBK',0,31,45);add('COLUBK',0x2a,54,68)
 tasks.extend(extra)
 @functools.lru_cache(None)
 def solve(t,mask):
  if not mask:return ()
  if any(tasks[i][3]<t+tasks[i][5] for i in range(len(tasks)) if mask>>i&1):return None
  for i in sorted([i for i in range(len(tasks)) if mask>>i&1],key=lambda i:tasks[i][3]):
   reg,v,lo,hi,addr,cost=tasks[i]
   for end in range(max(t+cost,lo),min(hi,cap)+1):
    d=end-t-cost
    if d==1:continue
    tail=solve(end,mask^(1<<i))
    if tail is not None:return ((reg,v,end,d,addr),)+tail
  return None
 DEADLINE_ROWS[y]=[{'register':t[0],'value':t[1],'earliest_end':t[2],'latest_end':min(t[3],cap),'RAM_source':t[4],'load_store_cycles':t[5]} for t in tasks]
 s=solve(start,(1<<len(tasks))-1)
 if s is None:raise RuntimeError(('NO SCHEDULE',y,cap,tasks))
 return s
