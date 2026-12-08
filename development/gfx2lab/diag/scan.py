import gzip,collections,struct,numpy as np,sys,json
from pathlib import Path
for p0 in sys.argv[1:]:
 p=Path(p0);frames=[];bl=[];ws=[];stack=[];errors=collections.Counter();regs=[]
 for l in gzip.open(p/'tia.log.gz','rt'):
  t=l.rstrip().split(',');k=t[0]
  if k=='CABIN_FRAME': frames.append((int(t[1]),int(t[2]),bytes.fromhex(t[3])))
  if k=='CABIN_BLANK':bl.append(tuple(map(int,t[1:4])))
  if k=='H5_RESUME':ws.append(tuple(map(int,t[1:3])))
  if k=='SAFE_STACK':stack.append(255-int(t[2]))
  if k in ('H5_GUARD_FAIL','P2_GUARD_FAIL','SAFE_OVERFLOW','SAFE_UNDERFLOW'):errors[k]+=1
 vis=[(c[1]-b[1])//76 for b,c in zip(bl,bl[1:]) if b[0]==0 and c[0]==2 and c[1]-b[1]>7600]
 viswork=[];vi=0
 for b,c in zip(bl,bl[1:]):
  if b[0]==0 and c[0]==2 and c[1]-b[1]>7600:
   while vi<len(ws) and ws[vi][0]<b[1]:vi+=1
   j=vi
   while j<len(ws) and ws[j][0]<c[1]:j+=1
   w=ws[vi:j];viswork.extend(x[0]-y[1] for y,x in zip(w,w[1:]));vi=j
 with gzip.open(p/'native-frames.gz','rb') as f,gzip.open(p/'p1-mask.gz','rb') as m:
  assert struct.unpack('<I',f.read(4))[0]==51200;a=[];masks=[];times=[]
  while q:=f.read(24):
   idx,cyc,sample=struct.unpack('<QQQ',q);times.append(cyc);a.append(np.frombuffer(f.read(51200),dtype='u1').reshape(320,160));assert idx==struct.unpack('<Q',m.read(8))[0];masks.append(np.frombuffer(m.read(51200),dtype='u1').reshape(320,160))
  print(p,'lines',collections.Counter(f[1] for f in frames),'vis',collections.Counter(vis),'work',max(viswork,default=-1),'stack',max(stack,default=-1),'deltas',collections.Counter(np.diff(times)), 'color count',collections.Counter(a[49].flatten()), 'green bounds',np.argwhere(a[49]==198).min(0),np.argwhere(a[49]==198).max(0), 'flags',errors)
  np.save(p/'frames.npy',np.array(a));np.save(p/'p1.npy',np.array(masks))
 (p/'ram.json').write_text(json.dumps([[i,n,ram.hex()] for i,n,ram in frames]));(p/'scan.json').write_text(json.dumps(dict(lines=dict(collections.Counter(f[1] for f in frames)),visible=dict(collections.Counter(vis)),work_max=max(viswork,default=-1),stack_max=max(stack,default=-1),deltas={int(k):v for k,v in collections.Counter(np.diff(times)).items()},errors=errors),indent=2))
