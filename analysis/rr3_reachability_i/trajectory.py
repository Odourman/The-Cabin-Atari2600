"""Read exact archived candidate trajectories. No RAM writes to ROM or emulator."""
import sys,json,gzip,collections,hashlib,heapq
from pathlib import Path
D=Path(__file__).resolve().parent; V=D.parent/'ver'; sys.path.insert(0,str(D.parent/'audit'));import model as m
idx=json.loads((D.parent.parent/'RAW_INDEX.json').read_text()); raw={k:v for a in idx.values() for k,v in a['files'].items()}
paths=[*V.glob('runs/verifygame_C_*/run.json'),*V.glob('research/continuation/matrix_runs/verifylong_C_*/run.json'),*V.glob('research/continuation/matrix_runs/verify_C_*/run.json')]
print('lanes',len(paths),flush=True)
results=[];anchors=[];eligible=[]
for p in sorted(paths):
 r=json.loads(p.read_text());d=p.parent; assert r['rom_sha']==hashlib.sha256(m.ROM).hexdigest(); assert (d/'loaded.bin').read_bytes()==m.ROM
 for n in ('run.json','tia.log.gz','loaded.bin','commands.bin'):
  f=d/n;k=str(f.relative_to(V));assert k in raw,(k,'missing index');assert hashlib.sha256(f.read_bytes()).hexdigest()==raw[k]['sha256'],k
 pth=str(d.relative_to(V));mode=r['mode'];nat=r.get('fixture') is None; c=collections.Counter();mx=collections.Counter();best=None;prev=None;poll=[];fi=0;start=None;actual_max=None;births=[]
 for l in gzip.open(d/'tia.log.gz','rb'):
  if l.startswith(b'HEALTH_TIMINT,'):poll.append(tuple(map(int,l.split(b',')[1:5])))
  elif l.startswith(b'H5_TAPE_START,'):start=int(l.split(b',')[1])
  elif l.startswith(b'H5_FIXTURE_READBACK,'):fi+=1
  elif l.startswith(b'CABIN_FRAME,'):
   _,i,lines,h=l.strip().split(b',');i=int(i);a=bytes.fromhex(h.decode());b=prev;prev=a;ts=poll;poll=[]
   if i<4 or b is None:continue
   c['mature']+=1
   if len(ts)!=2:c['missing_polls']+=1;continue
   vb,os=ts[0][1],ts[1][1];mx['vb']=max(mx['vb'],vb);mx['os']=max(mx['os'],os);c['over']+=vb>2600
   if not a[64] or a[65] or b[65] or not b[64]:continue
   c['live']+=1;mx['clock_frames']=max(mx['clock_frames'],3600*a[66]+60*a[67]+a[68]);mx['length_upper']=max(mx['length_upper'],a[2]);mx['length_lower']=max(mx['length_lower'],a[3]);mx['rank_sum']=max(mx['rank_sum'],a[2]+a[3]);
   dual=bool(b[69] and b[70]);fresh=bool(a[93]==5 and not b[19] and not b[110]&128);cut=(a[24]-b[24])%256;mh=(a[33]-b[33])%256;rh=(a[32]-b[32])%256;roll=a[66]!=b[66];alt=a[:2]!=b[:2] and cut==1
   flags={'dual':dual,'fresh':fresh,'cut':cut==1,'rankhit':rh==1,'monsterhit':mh==1,'minute':roll,'alt':alt,'axe_previous':b[16]==2,'axe_now':a[16]==2,'dual_fresh':dual and fresh,'dual_cut':dual and cut==1,'dual_fresh_cut':dual and fresh and cut==1,'dual_fresh_rankhit':dual and fresh and rh==1,'dual_fresh_cut_alt':dual and fresh and cut==1 and alt,'dual_fresh_cut_alt_axe':dual and fresh and cut==1 and alt and a[16]==2,'all':dual and fresh and cut==1 and alt and a[16]==2 and roll}
   for k,v in flags.items():c[k]+=v
   if dual:mx['dual_rank_sum']=max(mx['dual_rank_sum'],b[2]+b[3]);mx['dual_vb']=max(mx['dual_vb'],vb)
   if dual and fresh:mx['dual_fresh_vb']=max(mx['dual_fresh_vb'],vb)
   if dual and cut:mx['dual_cut_vb']=max(mx['dual_cut_vb'],vb)
   # true Frame entry b, previous overscan already sampled joystick; prospective input for current overscan cannot change VBLANK. To choose fresh attack at current VBLANK, branch one frame earlier.
   if nat and dual and not b[19] and not b[93] and b[2]+b[3]>8:
    score=(min(abs(b[71+k]-b[12])+abs(b[73+k]-b[13]) for k in (0,1)), -int(b[2]+b[3]), -vb)
    eligible.append(dict(lane=pth,frame=i,mode=mode,score=score,pre=b.hex(),post=a.hex(),vb=vb,os=os))
   if nat and (actual_max is None or vb>actual_max['vb']):actual_max=dict(lane=pth,frame=i,mode=mode,pre=b.hex(),post=a.hex(),vb=vb,os=os)
   for k in (0,1):
    if not b[69+k] and a[69+k]:births.append((i,k,a[66],a[69+k],a[79+k],a[81+k],a[22]))
 assert (fi==0)==nat,(pth,fi,nat)
 results.append(dict(lane=pth,mode=mode,natural=nat,fixture_count=fi,tape_start=start,counts=dict(c),max=dict(mx),births=births,actual_max=actual_max));print(pth,nat,dict(c),dict(mx),flush=True)
# keep selected candidates & summary, not bulk historical files
eligible.sort(key=lambda q:q['score']); (D/'trajectory.json').write_text(json.dumps(results,indent=2));(D/'eligible.json').write_text(json.dumps(eligible,indent=2));print('eligible',len(eligible),'natural total',sum(x['counts'].get('mature',0) for x in results if x['natural']))
