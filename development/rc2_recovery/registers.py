#!/usr/bin/env python3
"""Actual updated TIA clocks. Compare visible writes per frame; only GRP1 mask
bits may disappear, no timing change. Delay-aware PF changed-bit deadlines."""
import sys,collections,json
from pathlib import Path
B,D=map(Path,sys.argv[1:3]);ids=set(range(11,11+int(sys.argv[3]))) if sys.argv[3]!='natural' else {3964,3966,3968,3978,3980,3982,3992,3994,3996}
def trace(d):
 frame=1;vis=False;old={13:0,14:0,15:0};slots=collections.Counter();records=[];prior_line=None;min_margin=999;late=[];changed=0;ws=[]
 for l in (d/'tia.log').open():
  if l.startswith('CABIN_FRAME,'):
   if frame in ids:yield frame,records,min_margin,late,changed,ws
   frame=int(l.split(',')[1])+1;records=[];slots.clear();prior_line=None;min_margin=999;late=[];changed=0;ws=[]
  elif l.startswith('VERIFY_TIA_UPDATED,'):
   a,v,cy,clk=map(int,l.strip().split(',')[1:]);line=(cy*3-clk)//228
   if a==1:vis=not(v&2)
   if line!=prior_line:slots.clear();prior_line=line
   if frame in ids and vis:
    records.append((a,v,cy,clk,line))
    if a==2:ws.append((cy,clk,line))
   if a not in old:continue
   p=old[a];old[a]=v
   if not vis:continue
   j=slots[a];slots[a]+=1
   if frame not in ids or p==v:continue
   order={13:[4,5,6,7],14:[7,6,5,4,3,2,1,0],15:[0,1,2,3,4,5,6,7]}[a]
   bits=[i for i,b in enumerate(order) if (p^v)&1<<b]
   if not bits:continue
   deadline={13:68,14:84,15:116}[a]+80*(j>0)+4*min(bits);margin=deadline-(clk+2)
   min_margin=min(min_margin,margin);changed+=1
   if margin<=0:late.append([a,p,v,clk,deadline,margin])
c=collections.Counter();mi=999;bad=[]
for (i,o,om,ol,oc,ow),(j,n,nm,nl,nc,nw) in zip(trace(B),trace(D)):
 assert i==j;assert len(o)==len(n),(i,len(o),len(n))
 c['frames']+=1;mi=min(mi,nm);c['pf_changed']+=nc;c['late']+=len(nl)
 assert oc==nc and om==nm and not ol and not nl,(i,om,nm,ol,nl)
 previous_old=previous_new=None
 for a,b in zip(o,n):
  assert a[0]==b[0] and a[2:]==b[2:],(i,a,b)
  if a[1]!=b[1]:
   # GRP1 only, no added bits.
   if a[0]==28:
    assert a[1]&b[1]==b[1],(i,a,b)
    c['grp1_value_changes']+=1
   elif a[0]==2:
    # WSYNC is a write strobe; data bus value is irrelevant. Some kernel
    # paths immediately strobe with A still holding the preceding GRP1.
    assert previous_old and previous_new and previous_old[0]==28 and previous_new[0]==28 and a[1]==previous_old[1] and b[1]==previous_new[1] and a[1]&b[1]==b[1],(i,a,b,previous_old,previous_new)
    c['wsync_ignored_data_changes']+=1
   else:raise AssertionError((i,a,b))
  previous_old,previous_new=a,b
  c['visible_writes']+=1
 for x,y in zip(nw,nw[1:]):
  cyc=y[0]-x[0]-((228-x[1])%228)//3
  assert 0<=cyc<=76,(i,x,y,cyc)
  c['wsync_intervals']+=1;c['wsync_max']=max(c['wsync_max'],cyc)
assert c['frames']==len(ids),(c,len(ids))
out={'counts':dict(c),'minimum_pf_slack':mi};(D/'rc2-registers.json').write_text(json.dumps(out,indent=2));print('RC2_REGISTERS',D.name,json.dumps(out),flush=True)
