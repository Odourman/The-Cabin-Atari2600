#!/usr/bin/env python3
"""Sealed differential gate. Strict capture scope, tail separately diagnosed.
Actual cart bytes dumped by observer; replay receipt records consumed reads."""
from pathlib import Path
import sys,hashlib,struct,gzip,json,collections,itertools
E=Path(sys.argv[1]);n=int(sys.argv[2]);mode=sys.argv[3]
hashes={'original':'e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796','candidate':'55c27a232e360de1e398155a4df8f60d42d7a614ce4be3f6c3dc16935ab3bb3b'}
def sha(b):return hashlib.sha256(b).hexdigest()
def log(path,n,guard):
 frames=[];events=[];tail=[];poll=[];visible=0;marks={};bus=[];holes=[];errors=[];tail_errors=[];last=0;fixture=[];incomplete=False;capture_closed=False
 for l in path.open():
  l=l.rstrip('\n');s=l.split(',');tag=s[0]
  if tag=='HEALTH_TIMINT':
   p=tuple(map(int,s[1:]));assert len(p)==4
   poll.append(p)
  if tag=='GR_VISIBLE':
   assert len(bytes.fromhex(s[1]))==128;visible+=1
   if last>=3 and len(poll)!=1:
    (errors if last<n else tail_errors).append([last+1,'phase_order'])
  if tag=='CABIN_FIXTURE':fixture.append(int(s[1]))
  if tag in ('CABIN_INPUT_COMPLETE','CABIN_GZIP_COMPLETE','CABIN_MASK_COMPLETE'):
   assert tag not in marks;marks[tag]=last
  if tag in ('CABIN_INPUT_MISMATCH','CABIN_INPUT_REPLAY_TRAILING_BYTES','RR_FORBIDDEN_READ'):errors.append([last,tag])
  if tag=='CABIN_FRAME':
   i,sc=int(s[1]),int(s[2]);assert i==last+1 and len(bytes.fromhex(s[3]))==128;last=i
   es=errors if i<=n else tail_errors
   if (i==1 and sc not in (29,262)) or (i>1 and sc!=262):es.append([i,'raster',sc])
   if i>3:
    if len(poll)!=2 or visible!=1:es.append([i,'phase',len(poll),visible])
    else:
     vb,os=poll
     if vb[2]!=64 or os[2]!=64 or vb[0]>=os[0] or vb[1]<0 or os[1]<0:es.append([i,'poll_invalid'])
     if vb[1]>2600:es.append([i,'vb_budget',vb[1]])
     if os[1]>2150:es.append([i,'os_budget',os[1]])
     if (vb[3]|os[3])&128:es.append([i,'riot_timeout'])
   if i<=n:frames.append((sc,s[3],tuple(poll)))
   poll=[];visible=0
  if tag=='RR_HOLE_READ' and last<n:
   assert len(s)==9 and s[3]=='1',l
   holes.append(tuple(s[1:]))
  if tag=='RR_BUS':
   if int(s[1])<=n:bus.append((int(s[1]),int(s[2]),s[3],s[4],int(s[5]),int(s[6]),s[7]))
  # Include TIA register write timings, exact complete state and frame signals;
  # exclude extra telemetry after endpoint (not part of received tape).
  if last<n or (last==n and tag in ('CABIN_FRAME','CABIN_CLATCH','RR_BUS')):
   if tag in ('HEALTH_TIMINT','GR_VISIBLE','CABIN_FRAME','CABIN_AUDIO','CABIN_BLANK','CABIN_SYNC','CABIN_CLATCH','VERIFY_TIA_UPDATED'):events.append(l)
 assert len(frames)==n and all(marks.get(t)==n for t in ('CABIN_INPUT_COMPLETE','CABIN_GZIP_COMPLETE','CABIN_MASK_COMPLETE'))
 assert (mode=='fixture' and fixture==[11]) or (mode=='natural' and not fixture)
 if guard:assert len(bus)==n and all(x[0]==j and x[1]>0 and x[5]>0 for j,x in enumerate(bus,1)) and sum(x[4] for x in bus)==len(holes)
 return {'frames':frames,'events':events,'bus':bus,'holes':holes,'errors':errors,'tail_errors':tail_errors,'tail_frames':last-n,'partial_tail':bool(poll or visible),'max_vb':max(f[2][0][1] for f in frames[3:]),'max_os':max(f[2][1][1] for f in frames[3:])}
def capture(d):
 a=gzip.open(d/'native-frames.gz','rb');b=gzip.open(d/'p1-mask.gz','rb')
 assert a.read(4)==struct.pack('<I',51200)
 h=hashlib.sha256();m=hashlib.sha256();p=hashlib.sha256();old=None
 for i in range(1,n+1):
  header=a.read(24);maskid=b.read(8);raw=a.read(51200);mask=b.read(51200)
  assert len(raw)==len(mask)==51200 and set(mask)<={0,1}
  j,cy,sample=struct.unpack('<QQQ',header);assert j==i==struct.unpack('<Q',maskid)[0]
  if old:assert cy-old[0]==19912 and sample-old[1]==524
  old=cy,sample;h.update(raw);m.update(mask);p.update(header)
 assert a.read(1)==b.read(1)==b''
 a.close();b.close()
 pcm=(d/'native-audio.s16').read_bytes();assert len(pcm)>=sample*2 and len(pcm)%2==0
 return {'pixels':h.hexdigest(),'mask':m.hexdigest(),'periods':p.hexdigest(),'pcm':sha(pcm[:sample*2]),'samples':sample}
out={}
for name,hashv in hashes.items():
 d=E/name;assert sha((d/'loaded.bin').read_bytes())==hashv
 assert (d/'receipt.bin').read_bytes()==(E/'tape.bin').read_bytes()
 L=log(d/'tia.log',n,True);C=capture(d)
 out[name]={**{k:v for k,v in L.items() if k not in ('frames','events','bus','holes')},**C,'rom_sha256':hashv,'rom_bus_reads':sum(x[1] for x in L['bus']),'tia_events':len(L['events']),'physical_hole_reads':len(L['holes']),'physical_no_read_status':'FAIL' if L['holes'] else 'PASS','functional_hole_reads':0,'instructions':sum(x[5] for x in L['bus']),'hole_addresses':dict(collections.Counter(x[0] for x in L['holes'])),'hole_opcodes':dict(collections.Counter(x[4] for x in L['holes'])),'first_holes':L['holes'][:8]}
 if name=='original':a=L;ac=C
 else:
  assert a['frames']==L['frames'] and a['events']==L['events'] and ac==C,'state/TIA/pixel/audio mismatch'
  assert [x[:3]+x[4:] for x in a['bus']]==[x[:3]+x[4:] for x in L['bus']],'non-dummy bus or CPU instruction digest mismatch'
  assert [x[:1]+x[2:] for x in a['holes']]==[x[:1]+x[2:] for x in L['holes']],'dummy address/PC/timing mismatch'
  out['different_raw_bus_frames']=sum(x[3]!=y[3] for x,y in zip(a['bus'],L['bus']))
  out['different_dummy_values']=sum(x[1]!=y[1] for x,y in zip(a['holes'],L['holes']))
  out['physical_no_read_gate']='FAIL' if L['holes'] else 'PASS'
  (E/'hole-reads.json').write_text(json.dumps({'original':a['holes'],'candidate':L['holes']},indent=2))
 # Hard timing remains separate from behavior equality, fixture may be expected red.
 expected=[[11,'os_budget',2153]] if mode=='fixture' else []
 assert L['errors']==expected,L['errors'][:20]
 out[name]['timing_status']='FAIL' if L['errors'] else 'PASS'
# Exact historical frame-state and poll anchors, pixel and PCM identity from prior qualified unmodified-direct-peek harness.
old=E/'historical'
if old.exists():
 oldlog=log(old/'tia.log',n,False);oc=capture(old)
 assert oldlog['frames']==a['frames'],'historical RAM/polls diverge'
 assert ac==oc,'historical raster/audio diverge'
 out['historical_match']=True
out['differential_status']='BEHAVIOR_EQUIVALENCE_PASS_PHYSICAL_READ_GATE_'+out['physical_no_read_gate'];out['frames']=n;out['classification']=mode
(E/'result.json').write_text(json.dumps(out,indent=2));print('RR_DIFF',json.dumps(out),flush=True)
