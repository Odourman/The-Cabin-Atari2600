import gzip,collections,json,sys
from pathlib import Path
D=Path(__file__).parent
r={}
for p in sys.argv[1:]:
 path=Path(p);w=[];vb=None;cost=[];phase=[[],[],[]];frame=0
 for l in gzip.open(path/'tia.log.gz','rb'):
  t=l.rstrip().split(b',');k=t[0]
  if k==b'CABIN_BLANK' and t[1]==b'0':vb=int(t[2])-int(t[3])//3
  if k==b'H5_RESUME':w.append(tuple(map(int,t[1:3])))
  if k==b'GR_VISIBLE':vis=bytes.fromhex(t[1].decode())
  if k==b'CABIN_FRAME':
   i=int(t[1]);
   if i>3 and vb is not None and vis[0xc0-128] and vis[0xc1-128]<72:
    x=[(b-vb)//76 for a,b in w];work=[(b-vb)//76 for a,b in w]
    q={ (b-vb)//76:c-b for (a,b),(c,d) in zip(w,w[1:]) if 16<=(b-vb)//76<=42 }
    assert len(q)==27,(path,i,len(q));cost.append(sum(q.values()));
    for line,v in q.items():phase[(line-16)%3].append(v)
   w=[];vb=None
 r[path.name]={'room_frames':len(cost),'producer_scanlines':27,'wall_clock_cycles':27*76,'observed_work_cycles_min_max':[min(cost),max(cost)],'per_phase_work_min_max':[[min(a),max(a)] for a in phase]}
print(json.dumps(r,indent=2));(D/'producer_cost.json').write_text(json.dumps(r,indent=2))
