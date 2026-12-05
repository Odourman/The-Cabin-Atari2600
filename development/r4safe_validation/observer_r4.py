#!/usr/bin/env python3
"""Read back historical sealed RR1 reference vs new SAFE observer's RR1 arm.
No replay, no extra native campaign. Compare exact old vs new raw capture."""
from pathlib import Path
import zipfile,gzip,hashlib,io,json,struct
D=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def stream_hash(f):
 h=hashlib.sha256()
 for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def telemetry(f,n):
 h=hashlib.sha256();count=0;last=0
 for l in f:
  if l.startswith(b'CABIN_FRAME,'):last=int(l.split(b',')[1])
  if last>n:break
  if l.startswith((b'VERIFY_TIA_UPDATED,',b'CABIN_FRAME,',b'GR_VISIBLE,',b'HEALTH_TIMINT,',b'CABIN_AUDIO,',b'CABIN_SYNC,',b'CABIN_BLANK,',b'CABIN_CLATCH,')):
   # frame n belongs to sealed capture, subsequent next-frame writes do not.
   if last<n or l.startswith((b'CABIN_FRAME,',b'CABIN_CLATCH,')):h.update(l);count+=1
 return h.hexdigest(),count
out={}
for lane,n in [('A',6030),('B',6030),('REACHABLE',3665),('DIAG',14)]:
 p=D/'native'/lane/'original';z=zipfile.ZipFile(D.parent/f'RR1_SAFE_NATIVE_{lane}.zip');manifest={line.split(None,1)[1].strip().removeprefix('./'):line.split()[0] for line in z.read('SHA256SUMS.txt').decode().splitlines()};assert set(manifest)==set(x for x in z.namelist() if not x.endswith('/') and x!='SHA256SUMS.txt')
 for name,h in manifest.items():
  with z.open(name) as f:assert stream_hash(f)==h,name
 assert z.read('candidate/loaded.bin')==(p/'loaded.bin').read_bytes() and z.read('candidate/receipt.bin')==(p/'receipt.bin').read_bytes()
 vals={}
 for name in ['native-frames.gz','p1-mask.gz']:
  with gzip.GzipFile(fileobj=z.open('candidate/'+name)) as a,gzip.open(p/name,'rb') as b:
   x,y=stream_hash(a),stream_hash(b);assert x==y,(lane,name);vals[name]=x
 with gzip.open(p/'native-frames.gz','rb') as f:
  f.seek(4+(n-1)*(24+51200));sample=struct.unpack('<QQQ',f.read(24))[2]
 with z.open('candidate/native-audio.s16') as a,(p/'native-audio.s16').open('rb') as b:assert sha(a.read(sample*2))==sha(b.read(sample*2));vals['pcm_samples']=sample
 with gzip.GzipFile(fileobj=z.open('candidate/tia.log.gz')) as a,gzip.open(p/'tia.log.gz','rb') as b:
  x,y=telemetry(a,n),telemetry(b,n);assert x==y,(lane,'telemetry',x,y);vals['telemetry']=x
 out[lane]={'frames':n,'manifest_entries':len(manifest),'status':'PASS',**vals};print(lane,out[lane],flush=True)
(D/'observer-result.json').write_text(json.dumps(out,indent=2))
