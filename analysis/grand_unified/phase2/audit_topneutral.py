from pathlib import Path
import gzip,struct,numpy as np,hashlib,collections,json
D=Path(__file__).parent; meta=json.loads((D/'edge_resume_fixtures.json').read_text()); N=len(meta)+10; raw=(D/'edge_resume_fixtures.bin').read_bytes()
# Protected live state, including all persistent variables from ram.inc. Render aliases excluded only on intended edge changes.
protected=[*range(0x80,0x9b),0xa0,0xa1,*range(0xc0,0xe0),0xee,*range(0xf0,0xf5)]; protected.remove(0x90) # render scheduler intentionally differs on corrected axe slots

def trace(p):
 frames=[];readback=bytearray();tia=[];audio=[];vis=None;poll=[];latch=None;sp=None
 for l in gzip.open(p/'tia.log.gz','rb'):
  q=l.strip().split(b','); k=q[0]
  if k==b'H5_FIXTURE_READBACK':readback.extend(bytes.fromhex(q[2].decode()))
  elif k==b'GR_VISIBLE':vis=bytes.fromhex(q[1].decode())
  elif k==b'HEALTH_TIMINT':poll.append(tuple(map(int,q[1:])))
  elif k==b'CABIN_AUDIO':audio.append(l)
  elif k==b'VERIFY_TIA_UPDATED':tia.append(l)
  elif k==b'CABIN_FRAME':
   i=int(q[1]);assert i==len(frames)+1
   frames.append(dict(sc=int(q[2]),ram=bytes.fromhex(q[3].decode()),vis=vis,polls=poll,audio=hashlib.sha256(b''.join(audio)).hexdigest(),tia=hashlib.sha256(b''.join(tia)).hexdigest()));vis=None;poll=[];audio=[];tia=[]
   if i==N:break
 assert bytes(readback)==raw,(len(readback),len(raw));assert len(frames)==N
 return frames
p=D/'runs/edge_resume_base';q=D/'runs/edge_resume_topneutral';A=trace(p);B=trace(q);print('readbacks exact',len(meta),flush=True)
c=collections.Counter();d=collections.Counter();diffbytes=collections.Counter();vbd=collections.Counter();osd=collections.Counter();bad=[];examples=[];pcm_equal=None
with gzip.open(p/'native-frames.gz','rb') as pa,gzip.open(q/'native-frames.gz','rb') as pb,gzip.open(p/'p1-mask.gz','rb') as ma,gzip.open(q/'p1-mask.gz','rb') as mb:
 assert pa.read(4)==pb.read(4)==struct.pack('<I',51200)
 for i in range(1,N+1):
  ha=struct.unpack('<QQQ',pa.read(24));hb=struct.unpack('<QQQ',pb.read(24));a=np.frombuffer(pa.read(51200),dtype='u1');b=np.frombuffer(pb.read(51200),dtype='u1');assert ha[0]==hb[0]==i
  assert struct.unpack('<Q',ma.read(8))[0]==struct.unpack('<Q',mb.read(8))[0]==i;am=np.frombuffer(ma.read(51200),dtype='u1')!=0;bm=np.frombuffer(mb.read(51200),dtype='u1')!=0
  if i<=10:continue
  m=meta[i-11];x=A[i-1];y=B[i-1];kind='positive' if m['positive'] and m['aim']==3 else 'negative';c[kind]+=1
  if x['vis'] is None or y['vis'] is None:bad.append([i,'no vis']);continue
  ai=x['vis'][0x9d-128];bi=y['vis'][0x9d-128]
  changed=int(np.sum(a!=b));outside=int(np.sum((a!=b)&~(am|bm)));aw=int(np.sum(am&(a==12)));bw=int(np.sum(bm&(b==12)))
  if kind=='positive':
   c['positive_baseline_empty']+=int(ai==12 and not am.any());c['positive_candidate_live']+=int(bi==0 and bm.any());c['positive_candidate_no_p1']+=int(not bm.any());c['positive_candidate_axe']+=int(bi==12);c['positive_changed_pixels']+=changed
   if not(ai==12 and not am.any() and bi!=12):bad.append([i,'positive selection',ai,bi,int(am.sum()),int(bm.sum())]);
  else:
   c['negative_pixel_diff']+=int(changed!=0);c['negative_mask_diff']+=int(not np.array_equal(am,bm));c['negative_axe_loss']+=int(aw>bw)
   if changed or not np.array_equal(am,bm):bad.append([i,'negative pixels',changed,int(am.sum()),int(bm.sum()),m])
  if outside:c[kind+'_outside_pixels']+=outside;bad.append([i,'outside',outside])
  if x['audio']!=y['audio']:c[kind+'_audio_trace_diff']+=1
  if x['tia']!=y['tia']:c[kind+'_tia_trace_diff']+=1
  if x['ram']!=y['ram']:
   for j,(aa,bb) in enumerate(zip(x['ram'],y['ram'])):
    if aa!=bb:diffbytes[(kind,j+128)]+=1
   ds=[j for j in protected if x['ram'][j-128]!=y['ram'][j-128]]
   if ds:bad.append([i,'protected RAM',[hex(j) for j in ds]])
   c[kind+'_ram_diff']+=1
  if ha[1:]!=hb[1:]:c[kind+'_meta_diff']+=1
  if x['sc']!=262 or y['sc']!=262 or len(x['polls'])!=2 or len(y['polls'])!=2 or any(t[3]&128 or t[2]!=64 or t[1]>cap for t,cap in zip(y['polls'],(2600,2150))):bad.append([i,'timing',x['sc'],y['sc'],y['polls']])
  else:
   vbd[(kind,y['polls'][0][1]-x['polls'][0][1])]+=1;osd[(kind,y['polls'][1][1]-x['polls'][1][1])]+=1;d['maxvb']=max(d['maxvb'],y['polls'][0][1]);d['maxos']=max(d['maxos'],y['polls'][1][1]);d['basevb']=max(d['basevb'],x['polls'][0][1]);d['baseos']=max(d['baseos'],x['polls'][1][1]);
  if len(examples)<15 and m['positive']:examples.append([i,m,ai,bi,int(am.sum()),int(bm.sum()),changed,outside])
 assert not pa.read(1) and not pb.read(1) and not ma.read(1) and not mb.read(1)
 an=(p/'native-audio.s16').read_bytes()[:ha[2]*2];bn=(q/'native-audio.s16').read_bytes()[:hb[2]*2];pcm_equal=an==bn
res=dict(counts=dict(c),maxima=dict(d),vb_delta={str(k):v for k,v in vbd.items()},os_delta={str(k):v for k,v in osd.items()},changed_ram={str(k):v for k,v in diffbytes.items()},bad_count=len(bad),bad_examples=bad[:100],examples=examples,pcm_equal=pcm_equal,pcm_bytes=[len(an),len(bn)])
(D/'edge_topneutral_audit.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items() if k not in ('bad_examples','examples')},indent=2));print('bad',bad[:10])
