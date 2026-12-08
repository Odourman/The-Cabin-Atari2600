"""Compare sealed captures, not uncontrolled log/PCM tails. Include strict TIA timing and CPU state at available watch points."""
from pathlib import Path
import hashlib,gzip,struct,collections,json,sys,os,concurrent.futures,subprocess,re
D=Path(__file__).resolve().parent
PFX=(b'VERIFY_TIA_UPDATED,',b'H5_RESUME,',b'CABIN_FRAME,',b'HEALTH_TIMINT,',b'SAFE_STACK,',b'H5_CLATCH_ALL,',b'CABIN_CLATCH,',b'H5_READ,',b'H5_RIOT_INPUT,',b'CABIN_AUDIO,',b'CABIN_BLANK,',b'GR_VISIBLE,',b'QUAL_BANK,',b'RR_S,',b'RR_E,',b'RR_OP,',b'H5_FIXTURE_READBACK,')
def sha(f,limit=None):
 h=hashlib.sha256();n=0
 while True:
  b=f.read(1024*1024 if limit is None else min(1024*1024,limit-n))
  if not b:break
  h.update(b);n+=len(b)
 return h.hexdigest(),n
def summary(p,n):
 assert (p/'complete.marker').read_text()=='COMPLETE\n',p
 with gzip.open(p/'native-frames.gz','rb') as f:
  size=struct.unpack('<I',f.read(4))[0];assert size==51200
  h=hashlib.sha256();meta=hashlib.sha256();m=None
  for i in range(1,n+1):
   z=f.read(24);m=struct.unpack('<QQQ',z);assert m[0]==i;(meta.update(z));v=f.read(size);assert len(v)==size;h.update(v)
  assert not f.read(1);pixels=h.hexdigest();met=meta.hexdigest()
 with gzip.open(p/'p1-mask.gz','rb') as f:mask=sha(f);assert mask[1]==n*51208
 with (p/'native-audio.s16').open('rb') as f:audio=sha(f,m[2]*2);assert audio[1]==m[2]*2
 hashes={z:hashlib.sha256() for z in PFX};counts=collections.Counter();poll=[];maxv=[0,0];errors=[];frames=0;stack=0;actual=[];lastframe=0;bus=[]
 # use fast regular expression for selected record prefixes
 rx=re.compile(b'^('+b'|'.join(re.escape(z) for z in PFX)+b')')
 with gzip.open(p/'tia.log.gz','rb') as f:
  for l in f:
   m0=rx.match(l)
   if m0:
    tag=m0[1];hashes[tag].update(l);counts[tag.decode()]+=1
   if l.startswith(b'HEALTH_TIMINT,'):poll.append(tuple(map(int,l.split(b',')[1:])))
   elif l.startswith(b'CABIN_FRAME,'):
    q=l.strip().split(b',');i=int(q[1]);assert i==lastframe+1;lastframe=i;frames+=1
    if i>3:
     if int(q[2])!=262 or len(poll)!=2 or any(x[3]&128 or x[2]!=64 or x[1]>cap for x,cap in zip(poll,[2600,2150])):errors.append((i,int(q[2]),poll))
     if len(poll)==2:maxv=[max(a,b[1]) for a,b in zip(maxv,poll)]
    poll=[]
    if i==n:break
   elif l.startswith(b'SAFE_STACK,'):stack=max(stack,255-int(l.split(b',')[2]))
 assert frames==n,(p,frames,n)
 return dict(n=n,framebuffer_sha=pixels,frame_metadata_sha=met,p1_sha=mask[0],pcm_sha=audio[0],pcm_bytes=audio[1],traces={k.decode():v.hexdigest() for k,v in hashes.items()},counts=dict(counts),max_vb=maxv[0],max_os=maxv[1],max_stack=stack,errors=errors)
def compare(a,b):
 keys=['framebuffer_sha','frame_metadata_sha','p1_sha','pcm_sha','pcm_bytes'];diff=[k for k in keys if a[k]!=b[k]];diff.extend(k for k in a['traces'] if a['traces'][k]!=b['traces'][k]);return diff
if __name__=='__main__':
 names=[('qualify_directed',955),('qualify_camper',1803),('bus_qual_directed',955),('bus_qual_camper_retry',1803)]
 vs=json.loads((D/'variants.json').read_text());names += [(v['name']+('_directed' if v['mode']=='xor' else '_camper'),955 if v['mode']=='xor' else 1803) for v in vs]
 if len(sys.argv)>1:names=[tuple(x.split(':')) for x in sys.argv[1:]];names=[(a,int(b)) for a,b in names]
 def run(q):
  name,n=q;p=D/'runs'/name
  if not(p/'run.json').exists():return name,{'not_completed':True}
  try:
   s=summary(p,n);(p/'summary.json').write_text(json.dumps(s,indent=2));return name,s
  except Exception as e:return name,{'error':repr(e)}
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
  out=dict(ex.map(run,names))
 if len(sys.argv)==1:
  for name,s in out.items():
   if name.startswith('qualify') or 'traces' not in s:continue
   base=out['qualify_directed' if name.endswith('directed') else 'qualify_camper'];s['differences']=compare(base,s)
  (D/'native_equivalence.json').write_text(json.dumps(out,indent=2))
 print({n:{'diff':v.get('differences'),'errors':len(v.get('errors',[])),'maxvb':v.get('max_vb'),'maxos':v.get('max_os'),'problem':v.get('error',v.get('not_completed'))} for n,v in out.items()},flush=True)
