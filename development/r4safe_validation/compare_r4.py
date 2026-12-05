#!/usr/bin/env python3
"""Fail-closed sealed replay analysis. Report separate timing, video and audio gates.
No arbitrary scratch or bus waiver; R4's two exact sites qualified from actual loaded ROM."""
from pathlib import Path
import gzip,hashlib,struct,sys,collections,json,zipfile,itertools,io
from bus_gate import H,qualify,controls,state,read,sha
if not __debug__:raise RuntimeError('assertions mandatory')
class Reader:
 def __init__(self,d,n,expected):
  self.d=d;self.n=n;self.rom=(d/'loaded.bin').read_bytes();assert sha(self.rom)==H[expected];self.expected=expected
  self.site=[];self.holes=[];self.controls=None;self.markers={};self.fixtures=[];self.stack=[];self.errors=[];self.tail=[];self.last=0;self.startup=[];self.watch=None;self.pair=None;self.group=None;self.mask=0;self.dead=0;self.grows=[];self.frames=0
  self.raw=gzip.open(d/'tia.log.gz','rt');self.pending=[]
 def __iter__(self):
  poll=[];visible=[];writes=[];audio=[];events=[]
  for l in self.raw:
   s=l.strip().split(',');tag=s[0];inside=self.last<self.n
   if tag in ('SAFE_FORBIDDEN_READ','SAFE_SCRATCH_READ_BEFORE_WRITE','CABIN_INPUT_MISMATCH','CABIN_INPUT_REPLAY_TRAILING_BYTES'):raise AssertionError(l)
   if tag=='SAFE_WATCH':
    assert self.watch is None and self.group is None;self.watch=int(s[1]);assert self.watch in (1,2)
    assert (self.pair is None)==(self.watch==1)
    continue
   if tag=='RR_S' and self.watch:
    assert self.group is None;self.group={'pre':state(s),'reads':[],'op':None}
   elif tag=='RR_OP' and self.watch:
    assert self.group is not None and self.group['op'] is None;self.group['op']=int(s[1],16)
   elif tag=='RR_R' and self.watch:
    assert self.group is not None;self.group['reads'].append(read(s))
   elif tag=='RR_W' and self.watch:raise AssertionError('write in watched LDA/CMP')
   elif tag=='RR_E' and self.watch:
    assert self.group is not None;self.group['post']=state(s)
    if self.watch==1:self.pair=[self.group]
    else:
     assert self.pair is not None;self.pair.append(self.group);q=qualify(self.pair,self.rom)
     if inside:
      self.site.append(q)
      if q['hole'] and self.controls is None:self.controls=controls(self.pair,self.rom)
     self.pair=None
    self.watch=None;self.group=None
   if inside and tag=='SAFE_HOLE':self.holes.append((int(s[1]),int(s[2],16),int(s[3],16),int(s[4]),int(s[5],16),int(s[6]),int(s[7])))
   if inside and tag=='SAFE_GROW_RETURN':self.dead=7;self.grows.append((self.last+1,int(s[1])))
   if inside and tag=='SAFE_SCRATCH_OVERWRITE':
    bit={0xa6:1,0xbb:2,0xab:4}[int(s[3],16)];assert self.dead&bit;self.dead&=~bit
   if tag=='HEALTH_TIMINT':poll.append(tuple(map(int,s[1:])))
   if tag=='GR_VISIBLE':
    v=bytes.fromhex(s[1]);assert len(v)==128
    if inside:
     assert len(poll)==1 or self.last<3;visible.append((v,self.dead))
   if tag=='CABIN_FIXTURE':self.fixtures.append(int(s[1]))
   if tag in ('CABIN_INPUT_COMPLETE','CABIN_GZIP_COMPLETE','CABIN_MASK_COMPLETE'):
    assert tag not in self.markers;self.markers[tag]=self.last
   if tag=='VERIFY_TIA_UPDATED' and inside:
    a,v,cy,clk=map(int,s[1:]);assert 0<=clk<228;writes.append((a,v,cy,clk,self.mask))
    if a==1:self.mask=v&2
   if tag=='CABIN_AUDIO' and inside:audio.append(tuple(s[1:]))
   if tag in ('CABIN_BLANK','CABIN_SYNC','CABIN_CLATCH') and (inside or tag=='CABIN_CLATCH' and self.last==self.n):events.append(l.strip())
   if tag=='SAFE_STACK' and int(s[1])<=self.n:self.stack.append(tuple(map(int,s[1:])))
   if tag=='RR_BOUNDARY' or self.last<4 and tag.startswith('RR_') and tag!='RR_RESET_BEFORE':self.startup.append(l.strip())
   if tag=='CABIN_FRAME':
    i,sc=int(s[1]),int(s[2]);v=bytes.fromhex(s[3]);assert i==self.last+1 and len(v)==128;self.last=i
    es=self.errors if i<=self.n else self.tail
    if (i==1 and sc not in (29,262)) or (i>1 and sc!=262):es.append([i,'raster',sc])
    if i>3:
     if len(poll)!=2:es.append([i,'phase',len(poll)])
     else:
      vb,os=poll
      if vb[2]!=64 or os[2]!=64 or vb[0]>=os[0] or vb[1]<0 or os[1]<0:es.append([i,'poll_invalid'])
      if vb[1]>2600:es.append([i,'vb_budget',vb[1]])
      if os[1]>2150:es.append([i,'os_budget',os[1]])
      if (vb[3]|os[3])&128:es.append([i,'riot_timeout'])
    if i<=self.n:
     assert i<=3 or len(visible)==1
     yield (i,sc,v,self.dead,tuple(poll),visible,writes,audio,events)
    poll=[];visible=[];writes=[];audio=[];events=[]
  self.raw.close()
  assert all(self.markers.get(t)==self.n for t in ('CABIN_INPUT_COMPLETE','CABIN_GZIP_COMPLETE','CABIN_MASK_COMPLETE'))
  assert len(self.stack)==self.n and all(j==i and (i<=2 or sp>=0xf4) for i,(j,sp,_) in enumerate(self.stack,1))
  q=[(x[0],x[1],x[2],x[3],s['pc'],s['x'],1) for s in self.site for x in s['hole']];assert self.holes==q,('hole ledger mismatch',len(self.holes),len(q))
  # tail may be truncated by host, never qualify incomplete phases as a complete sealed frame
 def stats(self):return dict(timing_errors=self.errors,tail_errors=self.tail,tail_frames=self.last-self.n,stack_max=max(255-s[1] for s in self.stack[2:]),holes=len(self.holes),watched_pairs=len(self.site),physical_no_read='FAIL' if self.holes else 'PASS',functional_read='PASS',controls=self.controls,grows=len(self.grows))

def video(d,n):
 a=gzip.open(d/'native-frames.gz','rb');b=gzip.open(d/'p1-mask.gz','rb');assert a.read(4)==struct.pack('<I',51200)
 h=hashlib.sha256();m=hashlib.sha256();p=hashlib.sha256();old=None
 for i in range(1,n+1):
  header=a.read(24);maskid=b.read(8);raw=a.read(51200);mask=b.read(51200)
  assert len(raw)==len(mask)==51200 and set(mask)<={0,1}
  j,cy,sample=struct.unpack('<QQQ',header);assert j==i==struct.unpack('<Q',maskid)[0]
  if old:assert cy-old[0]==19912 and sample-old[1]==524
  old=cy,sample;h.update(raw);m.update(mask);p.update(header)
 assert a.read(1)==b.read(1)==b'';a.close();b.close();pcm=(d/'native-audio.s16').read_bytes();assert len(pcm)>=sample*2 and len(pcm)%2==0
 return dict(pixels=h.hexdigest(),mask=m.hexdigest(),periods=p.hexdigest(),samples=sample,pcm=sha(pcm[:sample*2])),pcm[:sample*2]

def main(E,n,mode,lane):
 a,b=[Reader(E/k,n,k) for k in ('original','candidate')];assert all((q.d/'receipt.bin').read_bytes()==(E/'tape.bin').read_bytes() for q in (a,b));savings=[];diffs=collections.Counter();audio_delta=[];tia_delta=[];visible_count=0;all_audio=0;slow=[];error=[];dead_diffs=[]
 def compare_ram(x,y,dx,dy,label):
  assert dx==dy
  allowed=set(range(0xf5,0x100))|({0xa6} if dx&1 else set())|({0xbb} if dx&2 else set())|({0xab} if dx&4 else set())
  ds={i+128 for i,(u,v) in enumerate(zip(x,y)) if u!=v};assert ds<=allowed,(label,sorted(ds),allowed);diffs.update(hex(i) for i in ds)
 for x,y in itertools.zip_longest(a,b):
  assert x is not None and y is not None and x[:2]==y[:2];i=x[0];compare_ram(x[2],y[2],x[3],y[3],('end',i));assert x[3]==y[3]==0 or i<4
  assert len(x[5])==len(y[5]);
  for (ra,da),(rb,db) in zip(x[5],y[5]):compare_ram(ra,rb,da,db,('visible',i))
  if i>3:
   av,ao=x[4];bv,bo=y[4];assert av[2:]==bv[2:] and av[0]-bv[0]==av[1]-bv[1],(i,av,bv);assert ao[2:]==bo[2:],(i,ao,bo)
   assert ao[0]-bo[0]==ao[1]-bo[1],(i,ao,bo)
   row=(i,av[1],ao[1],bo[1],ao[1]-bo[1]);savings.append(row+(bv[1],))
   if row[-1]<0:slow.append(row)
  assert len(x[8])==len(y[8]);blank=2
  for e,f in zip(x[8],y[8]):
   if e!=f:
    ee,ff=e.split(','),f.split(',');assert ee[:2]==ff[:2]==['CABIN_BLANK','2'] and blank==2,(i,e,f)
    assert int(ee[2])*3-int(ee[3])==int(ff[2])*3-int(ff[3]),(i,e,f)
   if e.startswith('CABIN_BLANK,'):blank=int(e.split(',')[1])
  assert len(x[6])==len(y[6]);assert len(x[7])==len(y[7])
  for p,q in zip(x[7],y[7]):
   assert p[:2]==q[:2],('audio value/order',i,p,q);all_audio+=1
   if p!=q:audio_delta.append((i,p,q,int(q[2])-int(p[2])))
  for p,q in zip(x[6],y[6]):
   assert p[:2]==q[:2] and p[4]==q[4],('TIA sequence',i,p,q)
   if p[2:4]!=q[2:4]:
    assert p[4]==2,('unblanked write changed',i,p,q)
    # Any shifted non-audio TIA register is a separate open deadline check, not silently waived.
    tia_delta.append((i,p,q))
   if p[4]==0:visible_count+=1;assert p==q
 assert a.fixtures==b.fixtures==([11] if mode=='fixture' else [])
 assert len(savings)==n-3
 # Scope qualification: full watched sequences independently verified; semantic sequence compared by lower/upper owner mapping, index and CMP effective data/result.
 def key(q):return (0 if q['pc'] in (0xf085,0xf07d) else 1,q['x'],q['raw'][-1][2],q['post'][2],q['cmp_post'][5]&0x83)
 seq_a=[key(q) for q in a.site];seq_b=[key(q) for q in b.site]
 # R4 may skip or add a read in a legal zero-row path. Report rather than infer identity.
 watch_equiv=seq_a==seq_b
 for q in (a,b):
  with gzip.open(E/(q.expected+'-bus.json.gz'),'wt') as f:json.dump(q.site,f)
 caps=[video(q.d,n) for q in (a,b)];v0,v1=[q[0] for q in caps]
 assert all(v0[k]==v1[k] for k in ('pixels','mask','periods','samples')),'pixel/mask/period divergence'
 # exact PCM samples including differing sample counts/ranges, not just hashes
 pa,pb=[q[1] for q in caps];assert len(pa)==len(pb);pcm_count=0;pcm_first=None;pcm_last=None;pcm_max=0
 for j,(u,v) in enumerate(zip(struct.iter_unpack('<h',pa),struct.iter_unpack('<h',pb))):
  if u!=v:pcm_count+=1;pcm_first=j if pcm_first is None else pcm_first;pcm_last=j;pcm_max=max(pcm_max,abs(u[0]-v[0]))
 dumps=[p.name for p in a.d.glob('reset-*.bin')];assert dumps
 for d in dumps:assert (a.d/d).read_bytes()==(b.d/d).read_bytes(),d
 startup_delta=None
 for k,(u,v) in enumerate(itertools.zip_longest(a.startup,b.startup)):
  if u==v:continue
  assert u is not None and v is not None
  us,vs=u.split(','),v.split(',');assert us[0]==vs[0]=='RR_R'
  ur,vr=read(us),read(vs);assert ur[0:2]==vr[0:2] and ur[3:7]==vr[3:7] and ur[3]==1 and 0xf027<=ur[1]<0xf0d8 and ur[5]==2048
  assert ur[2]==a.rom[0x1000+(ur[1]&0xfff)] and vr[2]==b.rom[0x1000+(vr[1]&0xfff)] and ur[2]!=vr[2]
  startup_delta=(k,u,v);break
 baseline_expected=[[11,'os_budget',2153]] if lane in ('diag','surrogate') else []
 # Diagnostic surrogate may have different timing due to actual input/state; report if anchor fails.
 out=dict(lane=lane,frames=n,original=a.stats()|v0,candidate=b.stats()|v1,expected_original_errors=baseline_expected,baseline_error_match=a.errors==baseline_expected,candidate_timing_pass=not b.errors,max_vb=max(x[1] for x in savings),max_vb_candidate=max(x[5] for x in savings),vb_saving_minmax=[min(x[1]-x[5] for x in savings),max(x[1]-x[5] for x in savings)],max_os_original=max(x[2] for x in savings),max_os_candidate=max(x[3] for x in savings),saving_minmax=[min(x[4] for x in savings),max(x[4] for x in savings)],slower_frames=len(slow),slower_worst=min(slow,key=lambda x:x[4]) if slow else None,changed_tia_times=len(tia_delta),tia_types=dict(collections.Counter(p[0] for _,p,q in tia_delta)),unchanged_visible_writes=visible_count,audio_events=all_audio,changed_audio_events=len(audio_delta),audio_time_deltas=dict(collections.Counter(z[-1] for z in audio_delta)),pcm_different_samples=pcm_count,pcm_first=pcm_first,pcm_last=pcm_last,pcm_max_abs_difference=pcm_max,ram_diff_bytes=dict(diffs),watched_semantic_sequence_equal=watch_equiv,historical_absolute_no_read='FAIL',startup_first_delta=startup_delta,status='TARGETED_GRAPHICS_STATE_PASS_AUDIO_TIME_'+('DIFF' if audio_delta else 'EXACT'))
 (E/'result.json').write_text(json.dumps(out,indent=2));(E/'tia-time-delta.json').write_text(json.dumps(tia_delta));(E/'audio-delta.json').write_text(json.dumps(audio_delta));(E/'per-frame-timing.json').write_text(json.dumps(savings));print(json.dumps(out),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4])
