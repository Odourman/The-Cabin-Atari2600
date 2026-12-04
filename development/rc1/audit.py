#!/usr/bin/env python3
"""Native phase and PF changed-bit audit; retain raw failure traces."""
import sys,json,collections,gzip,struct,hashlib,csv
from pathlib import Path
import numpy as np
mode=sys.argv[1];D=Path(sys.argv[2])
def telemetry(d):
 t={};polls={};audio={};pending=[];sounds=[];inject=[]
 for l in (d/'tia.log').open():
  if l.startswith('HEALTH_TIMINT,'):pending.append(tuple(map(int,l.split(',')[1:])))
  elif l.startswith('CABIN_AUDIO,'):
   _,reg,val,cy=l.strip().split(',');sounds.append((reg,int(val),int(cy)))
  elif l.startswith('CABIN_FIXTURE,'):inject.append(int(l.split(',')[1]))
  elif l.startswith('CABIN_FRAME,'):
   _,n,sc,h=l.strip().split(',');n=int(n);t[n]=(int(sc),bytes.fromhex(h));polls[n]=pending;audio[n]=sounds;pending=[];sounds=[]
 return t,polls,audio,inject
T,P,A,I=telemetry(D);n=int(sys.argv[3]);q=collections.Counter();maxvb=maxos=0;bad=[]
for f,(sc,ram) in T.items():
 if f<=3:continue
 q['measured']+=1;q['non262']+=sc!=262
 p=P[f]
 if len(p)!=2:q['bad_poll_count']+=1;bad.append([f,'poll_count',len(p)]);continue
 vb,os=p;maxvb=max(maxvb,vb[1]);maxos=max(maxos,os[1])
 if vb[1]>2600 or os[1]>2150 or ((vb[3]|os[3])&128):q['bad_budget']+=1;bad.append([f,'budget',p])
 q['over2050']+=os[1]>2050
assert not any(q[k] for k in ('non262','bad_poll_count','bad_budget')),(dict(q),bad[:10])
result={'counts':dict(q),'max_vblank':maxvb,'max_overscan':maxos,'injections':len(I),'startup':[[k,v[0]] for k,v in T.items() if k<=3]}
if mode=='fixture':
 assert I==list(range(11,11+n)),(len(I),n)
elif mode=='natural':
 assert not I
else:raise ValueError(mode)
(D/'rc1-timing.json').write_text(json.dumps(result,indent=2));print('RC1_TIMING',D.name,json.dumps(result),flush=True)
# Exact same changed-bit deadline model as independent VERIFICATION FINAL.
if mode=='fixture':
 old={13:0,14:0,15:0};frame=1;vis=False;rows=collections.defaultdict(list);late=[];slack=[];seam=[]
 for l in (D/'tia.log').open():
  if l.startswith('CABIN_FRAME,'):frame=int(l.split(',')[1])+1
  if not l.startswith('VERIFY_TIA_UPDATED,'):continue
  _,a,v,cy,clk=l.split(',');a,v,cy,clk=map(int,(a,v,cy,clk))
  if a==1:vis=not v&2
  if a not in old:continue
  prev=old[a];old[a]=v
  if not vis or not 11<=frame<=10+n:continue
  line=(cy*3-clk)//228;k=(frame,line,a);j=len(rows[k]);rows[k].append(v)
  bits=list(range(4,8)) if a==13 else list(range(7,-1,-1)) if a==14 else list(range(8))
  delta=[i for i,b in enumerate(bits) if (prev^v)&1<<b]
  if not delta:continue
  deadline={13:68,14:84,15:116}[a]+(80 if j else 0)+4*min(delta);margin=deadline-(clk+2);slack.append(margin)
  w=dict(frame=frame,line=line,reg=a,old=prev,new=v,clock=clk,deadline=deadline,margin=margin,system_cycle=cy)
  if margin<=0:late.append(w)
  if a==14 and prev==254 and v==62 and j==0:seam.append(w)
 if slack:
  out={'changed_writes':len(slack),'min_slack':min(slack),'late':len(late),'witnesses':late,'FE_to_3E':seam}
  (D/'actual-bit-deadlines.json').write_text(json.dumps(out,indent=2));print('RC1_DEADLINES',D.name,len(slack),len(late),min(slack),'seams',len(seam),flush=True)
# Native capture raw frame comparison vs exact frozen reference.
if len(sys.argv)>4:
 B=Path(sys.argv[4]);TB,PB,AB,IB=telemetry(B)
 variant=sys.argv[5]
 keep=list(range(0x80,0x9b))+[0x99,0xa0,0xa1]+list(range(0xc0,0xe0))+[0xee,0xef]+list(range(0xf0,0xf5))
 counts=collections.Counter();diffs=collections.Counter();maskdiffs=collections.Counter();unexpected=[];timing_audio=[]
 ids=set(range(11,11+n)) if mode=='fixture' else set(int(r['frame']) for r in csv.DictReader((D/'frame-manifest.csv').open()))
 if mode=='natural':assert len(ids)==n and ids==set(int(r['frame']) for r in csv.DictReader((B/'frame-manifest.csv').open()))
 elif I!=IB:raise AssertionError(('fixture alignment',I[:3],IB[:3]))
 with gzip.open(D/'native-frames.gz','rb') as f,gzip.open(B/'native-frames.gz','rb') as g,gzip.open(D/'p1-mask.gz','rb') as mf,gzip.open(B/'p1-mask.gz','rb') as mg:
  assert f.read(4)==g.read(4)==struct.pack('<I',51200)
  for i in range(1,max(ids)+1):
   idx,cy,sample=struct.unpack('<QQQ',f.read(24));oldidx,oldcy,oldsample=struct.unpack('<QQQ',g.read(24));x=np.frombuffer(f.read(51200),np.uint8).reshape(320,160);y=np.frombuffer(g.read(51200),np.uint8).reshape(320,160)
   m=struct.unpack('<Q',mf.read(8))[0];om=struct.unpack('<Q',mg.read(8))[0];mx=np.frombuffer(mf.read(51200),np.uint8).reshape(320,160);my=np.frombuffer(mg.read(51200),np.uint8).reshape(320,160)
   assert idx==oldidx==m==om==i
   if i not in ids:continue
   counts['frames']+=1
   counts['state_diff']+=any(T[i][1][a-128]!=TB[i][1][a-128] for a in keep)
   counts['audio_event_diff']+= [(a,b) for a,b,c in A[i]]!=[(a,b) for a,b,c in AB[i]]
   if len(A[i])==len(AB[i]):
    for a,b in zip(A[i],AB[i]):
     if a[:2]==b[:2] and a[2]!=b[2]:counts['audio_time_diff']+=1;timing_audio.append(a[2]-b[2])
   counts['frame_cycle_diff']+=cy!=oldcy
   counts['sample_counter_diff']+=sample!=oldsample
   for yy,xx in np.argwhere(x!=y):
    key=(int(yy),int(xx),int(y[yy,xx]),int(x[yy,xx]));diffs[key]+=1
    allowed=(variant in ('A','B') and yy==134 and 16<=xx<=19 and y[yy,xx]==0x24 and x[yy,xx]==0x2a)
    allowed|=(variant=='B' and yy==14 and ((xx<10 and y[yy,xx]==0x22 and x[yy,xx]==0x2a) or (my[yy,xx] and not mx[yy,xx] and x[yy,xx]==0x2a)))
    if not allowed:
     counts['unexpected_pixel']+=1
     if len(unexpected)<100:unexpected.append([i,*key])
   for yy,xx in np.argwhere(mx!=my):
    key=(int(yy),int(xx),int(my[yy,xx]),int(mx[yy,xx]));maskdiffs[key]+=1
    if not(variant=='B' and yy==14 and my[yy,xx] and not mx[yy,xx]):
     counts['unexpected_mask']+=1
     if len(unexpected)<100:unexpected.append([i,'mask',*key])
   counts['p1_outside_floor']+=int(mx[:78].sum()+mx[178:].sum()+mx[78:178,:28].sum()+mx[78:178,132:].sum())
 out={'variant':variant,'counts':dict(counts),'pixel_diffs':[[*k,v] for k,v in sorted(diffs.items())],'p1_mask_diffs':[[*k,v] for k,v in sorted(maskdiffs.items())],'unexpected_examples':unexpected,'audio_cycle_delta_range':[min(timing_audio),max(timing_audio)] if timing_audio else None}
 (D/'rc1-paired.json').write_text(json.dumps(out,indent=2));print('RC1_PAIRED',D.name,json.dumps({'counts':dict(counts),'pixel_diffs':sum(diffs.values()),'p1_mask_diffs':sum(maskdiffs.values()),'unexpected_examples':unexpected[:4],'audio_cycle_delta_range':out['audio_cycle_delta_range']}),flush=True)
 assert not any(counts[k] for k in ('state_diff','audio_event_diff','unexpected_pixel','unexpected_mask','frame_cycle_diff','sample_counter_diff'))
