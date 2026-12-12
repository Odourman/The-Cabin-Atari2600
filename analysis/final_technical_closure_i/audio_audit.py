import json,gzip,struct,collections,pathlib,numpy as np
D=pathlib.Path(__file__).parent;R=D.parent/'ver/runs';pairs=json.load(open(D.parent/'ver/evidence/native_comparison.json'));pairs.append(json.load(open(D.parent/'ver/evidence/extended_comparison.json')));out=[]
def events(p):
 e=collections.defaultdict(list);a=[];states={}
 for l in gzip.open(p/'tia.log.gz','rt'):
  q=l.strip().split(',')
  if q[0]=='CABIN_AUDIO':a.append((q[1],int(q[2]),int(q[3])))
  elif q[0]=='CABIN_FRAME':n=int(q[1]);e[n]=a;a=[];states[n]=bytes.fromhex(q[3])
 return e,states
def seal(p):
 with gzip.open(p/'native-frames.gz','rb') as f:
  assert f.read(4)==struct.pack('<I',51200);o=[]
  while h:=f.read(24):
   n,cy,sm=struct.unpack('<QQQ',h);assert len(f.read(51200))==51200;o.append((n,cy,sm))
 return o
def rms(x):return float(np.sqrt(np.mean(x.astype(np.float64)**2)))
for q in pairs:
 if q['b']=='control_mask':continue
 a,b=[R/q[k] for k in ('a','b')];sa,sb=seal(a),seal(b);assert len(sa)==len(sb);n=min(sa[-1][2],sb[-1][2]);e,r=events(a);f,s=events(b);assert e.keys()==f.keys();shifts=[];bad=0;count=0
 for i in e:
  if len(e[i])!=len(f[i]):bad+=1
  for (reg,v,c),(rg,w,d) in zip(e[i],f[i]):
   count+=1
   if (reg,v)!=(rg,w):bad+=1
   if c!=d:shifts.append((i,reg,v,d-c))
 u=np.fromfile(a/'native-audio.s16',dtype='<i2',count=n).astype(np.int32);v=np.fromfile(b/'native-audio.s16',dtype='<i2',count=n).astype(np.int32);n=min(n,len(u),len(v));u=u[:n];v=v[:n];z=u-v;idx=np.flatnonzero(z);df=[];last=0
 for i,_,sm in sa:
  sm=min(sm,n);k=int(np.count_nonzero(z[last:sm]));
  if k:df.append((i,k))
  last=sm
 res=dict(a=a.name,b=b.name,samples=n,different=len(idx),events=count,reg_errors=bad,shift_count=len(shifts),shifts=dict(collections.Counter(x[3] for x in shifts)),shift_regs=dict(collections.Counter(x[1] for x in shifts)),max_abs_shift=max([abs(x[3]) for x in shifts],default=0),rms_base=rms(u),rms_candidate=rms(v),rms_diff=rms(z),peak_base=int(np.max(np.abs(u))),peak_candidate=int(np.max(np.abs(v))),clipped=int(np.count_nonzero((u==-32768)|(u==32767))+np.count_nonzero((v==-32768)|(v==32767))),max_abs_sample_delta=int(np.max(np.abs(z))),diff_frames=df,first_shift=shifts[:4],first_diff_sample=int(idx[0]) if len(idx) else None,last_diff_sample=int(idx[-1]) if len(idx) else None)
 out.append(res);print(b.name,n,len(idx),count,len(shifts),bad,res['max_abs_shift'],res['max_abs_sample_delta'],len(df),flush=True)
(D/'audio_results.json').write_text(json.dumps(out,indent=2));print('TOTAL',sum(q['samples'] for q in out),sum(q['different'] for q in out),sum(q['events'] for q in out),sum(q['shift_count'] for q in out),sum(q['reg_errors'] for q in out),'peak',max(q['peak_candidate'] for q in out),'maxsampledelta',max(q['max_abs_sample_delta'] for q in out),'clip',sum(q['clipped'] for q in out))
