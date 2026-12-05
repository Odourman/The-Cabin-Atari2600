#!/usr/bin/env python3
"""Re-execute every naturally observed GrowBlocked anchor from the actual
RR1/SAFE captures, tracking A6/AB/BB from call return to first overwrite."""
from pathlib import Path
import gzip,collections,json
D=Path(__file__).resolve().parent
exec((D/'model_safe.py').read_text().split('iso=[];')[0])
class AnchorCPU(CPU):
 def write(self,a,v):
  super().write(a,v)
  if a==1 and v==0 and self.phase_name=='full':self.at_visible=bytes(self.mem[128:256]);self.dead_visible=sorted(self.dead)
V=lambda r,k,i=0:r[m.S[3][k]-128+i]
def parse(d):
 T={};VV={};POLL={};Grow=set();last=0;poll=[];v=None;complete=None
 for l in gzip.open(d/'tia.log.gz','rt'):
  s=l.strip().split(',');tag=s[0]
  if tag=='GR_VISIBLE':v=bytes.fromhex(s[1])
  elif tag=='HEALTH_TIMINT':poll.append(tuple(map(int,s[1:])))
  elif tag=='SAFE_GROW_RETURN':Grow.add(last+1)
  elif tag=='CABIN_FRAME':
   last=int(s[1]);T[last]=bytes.fromhex(s[3]);VV[last]=v;POLL[last]=poll;poll=[];v=None
  elif tag=='CABIN_INPUT_COMPLETE':complete=last;break
 assert complete and complete==last
 tape=(d/'receipt.bin').read_bytes();pairs=list(zip(tape[::2],tape[1::2]));jf=[(b,pairs[i+1][1]) for i,(tag,b) in enumerate(pairs) if tag==74 and pairs[i+1][0]==70]
 pend=[(n,V(b,'JoyIndex'),bool(V(b,'Input')&128)) for n,b in sorted(T.items()) if V(b,'GRFlags')&128]
 assert len(jf)==len(pend) and all(j>>4==b and bool(f)==a for (j,f),(n,b,a) in zip(jf,pend))
 lookup={n:(j,f) for (j,f),(n,_,__) in zip(jf,pend)}
 return T,VV,POLL,Grow,lookup
out=[];fail=[];cache={}
for lane in ('A','B','REACHABLE'):
 arms=[parse(D/'native'/lane/x) for x in ('original','candidate')];assert arms[0][3]==arms[1][3]
 for n in sorted(arms[0][3]):
  records=[]
  for i,(T,VV,POLL,Grow,lookup) in enumerate(arms):
   assert n>3 and n in lookup and VV[n] is not None
   j,f=lookup[n];args=(T[n-1],j,255 if V(T[n],'RunMode')&64 else 191,V(T[n],'Input'))
   key=(i,args)
   if key not in cache:
    c=AnchorCPU(roms[i]);c.logmem=True;cost=c.full(*args);cache[key]=(cost,bytes(c.mem[128:256]),c.at_visible,c.dead_visible,c.dead,c.access)
   cost,after,vis,vd,dead,acc=cache[key]
   if cost[:2]!=(POLL[n][0][1],POLL[n][1][1]) or after!=T[n] or vis[:117]!=VV[n][:117]:
    fail.append({'lane':lane,'frame':n,'arm':i,'model':cost,'actual':[POLL[n][0][1],POLL[n][1][1]],'after_diffs':[(hex(k+128),a,b) for k,(a,b) in enumerate(zip(after,T[n])) if a!=b],'visible_diffs':[(hex(k+128),a,b) for k,(a,b) in enumerate(zip(vis[:117],VV[n][:117])) if a!=b]});continue
   assert vd==[166,171,187] and not dead and [x[-1] for x in acc if x[0]=='first_write']==[171,166,187]
   records.append(dict(arm=i,cost=cost,first_overwrites=acc,visible_dead=vd))
  if len(records)==2:out.append(dict(lane=lane,frame=n,records=records))
print('anchors',len(out),'failed',len(fail),'unique model executions',len(cache));print('first mismatches',fail[:2]);(D/'native-anchor-result.json').write_text(json.dumps({'matched_pairs':len(out),'unmatched':fail,'unique_model_executions':len(cache),'pairs':out},indent=2));assert not fail
