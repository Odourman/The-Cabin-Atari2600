"""Bounded one-frame input branches from truly observed input-only states.
Evaluate the original exact ROM instruction model; native replay required for any reachability conclusion.
No fixture or ROM overlay."""
import sys,json,gzip,collections,random
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'audit'));import model as m
MOV=[7,11,13,14,5,6,9,10,15]
# Input affects OS of frame n, then attacks at VBLANK of n+1. Select anchors with both monsters alive, fresh press possible, many rank cells, and near monsters.
anchors=[];actual=[]
for p in sorted((D/'natural').glob('*/run.json')):
 info=json.loads(p.read_text());d=p.parent; assert info['complete'] and info['fixture'] is None and (d/'loaded.bin').read_bytes()==m.ROM
 prev=None;poll=[];path=[]
 for l in gzip.open(d/'tia.log.gz','rb'):
  if l.startswith(b'HEALTH_TIMINT,'):poll.append(tuple(map(int,l.split(b',')[1:5])))
  elif l.startswith(b'CABIN_FRAME,'):
   _,i,lines,h=l.strip().split(b',');i=int(i);a=bytes.fromhex(h.decode());b=prev;prev=a;ts=poll;poll=[]
   if i<5 or b is None or len(ts)!=2 or not a[64] or a[65] or b[65] or not b[64]:continue
   vb,os=ts[0][1],ts[1][1];dual=bool(b[69] and b[70]);
   if dual and a[24]!=b[24]:actual.append(dict(lane=d.name,frame=i,vb=vb,os=os,pre=b.hex(),post=a.hex(),axe=a[16]==2,alt=a[:2]!=b[:2]))
   if not (a[69] and a[70] and b[69] and b[70]) or b[93] or not b[110]&128 or b[19] or b[2]+b[3]<12:continue
   # prioritize both enemy distances and rank size but preserve diversity.
   x,y=b[12:14];dist=[abs(b[71+k]+5-x-4)+abs(b[73+k]+8-y-5) for k in (0,1)]
   score=(sum(dist)-.7*(b[2]+b[3]),-vb,i)
   anchors.append(dict(lane=d.name,frame=i,mode=info['mode'],pre=b.hex(),post=a.hex(),vb=vb,os=os,score=score,rank=b[2]+b[3]))
# bounded diverse sampling: 20 best distance, 20 highest rank and 20 evenly spaced. All actual calibration attempted.
by=[];seen=set()
for cohort in [sorted(anchors,key=lambda a:a['score'])[:20],sorted(anchors,key=lambda a:-a['rank'])[:20],sorted(anchors,key=lambda a:(a['lane'],a['frame']))[::max(1,len(anchors)//20)][:20],sorted(anchors,key=lambda a:-a['vb'])[:10]]:
 for q in cohort:
  key=(q['lane'],q['frame']);
  if key not in seen:seen.add(key);by.append(q)
print('eligible anchors',len(anchors),'selected',len(by),'actual dual cuts',[(x['lane'],x['frame'],x['vb'],x['alt'],x['axe']) for x in actual],flush=True)
res=[];cal=[];errs=[]
for q in by:
 b=bytes.fromhex(q['pre']);a=bytes.fromhex(q['post']);sw=63 if q['mode']=='normal' else 127
 c=m.CPU();pred=c.full(b,(a[29]<<4)|15,sw,a[110]);diff=[i for i,(u,v) in enumerate(zip(c.mem[128:256],a)) if u!=v]
 cal.append(dict(lane=q['lane'],frame=q['frame'],actual=[q['vb'],q['os']],pred=list(pred),diff=diff));
 if diff or pred[:2]!=(q['vb'],q['os']):continue
 for j in MOV:
  c=m.CPU();p=c.full(b,j*16+15,sw,12);pre=bytes(c.mem[128:256]);
  if pre[65] or not (pre[69] and pre[70]) or pre[19] or pre[93] or pre[110]&128:continue
  c=m.CPU();v=c.full(pre,255,sw,140);post=bytes(c.mem[128:256]);
  rec=dict(lane=q['lane'],frame=q['frame'],mode=q['mode'],joy=j,predecessor=b.hex(),branch_pre=pre.hex(),post=post.hex(),first=list(p),second=list(v),cut=(post[24]-pre[24])%256,rankhit=(post[32]-pre[32])%256,monsterhit=(post[33]-pre[33])%256,alt=pre[:2]!=post[:2],dead=post[65],axe=post[16]==2)
  res.append(rec)
  if v[0]>2600:print('MODEL OVER',q['lane'],q['frame'],j,v,flush=True)
 print('calibrated',q['lane'],q['frame'],len(res),flush=True)
(D/'branch_results.json').write_text(json.dumps(dict(eligible=len(anchors),selected=len(by),calibration=cal,actual_dual_cuts=actual,branches=res),indent=2));print('SUMMARY',len(cal),sum(not q['diff'] and q['actual']==q['pred'][:2] for q in cal),len(res),'max',max((q['second'][0] for q in res),default=0),'cut',sum(q['cut']==1 for q in res),'alt',sum(q['alt'] and q['cut']==1 for q in res),flush=True)
for q in sorted(res,key=lambda q:q['second'][0],reverse=True)[:5]:print('TOP',q['lane'],q['frame'],q['joy'],q['second'],q['cut'],q['alt'],q['axe'],q['dead'],flush=True)
