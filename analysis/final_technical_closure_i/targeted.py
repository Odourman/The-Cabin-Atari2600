"""Read exact archived lanes, calibrate and generate bounded new diagnostic states. No ROM modification."""
import model as m, gzip, json, pathlib, collections, random, csv, itertools, hashlib
D=m.D;V=D.parent/'ver';S=m.S[3];R=m.ROM

def load(p):
 rows=[];fi={};prev=None;cur={k:[] for k in ('poll','joy','sw','fire')}
 for l in gzip.open(p/'tia.log.gz','rt'):
  q=l.strip().split(',');k=q[0]
  if k=='H5_FIXTURE_READBACK':fi[int(q[1])]=bytes.fromhex(q[2])
  elif k=='HEALTH_TIMINT':cur['poll'].append(int(q[2]))
  elif k=='H5_RIOT_INPUT':cur['joy' if q[2]=='640' else 'sw'].append(int(q[3]))
  elif k=='H5_READ' and q[2]=='12':cur['fire'].append(int(q[3]))
  elif k=='CABIN_FRAME':
   n=int(q[1]);r=bytes.fromhex(q[3]);pre=fi[n]+prev[117:] if n in fi and prev else prev
   if pre and len(cur['poll'])==2 and cur['joy'] and cur['sw'] and cur['fire']:rows.append(dict(n=n,pre=pre,post=r,p=cur['poll'],joy=cur['joy'][-1],sw=cur['sw'][-1],fire=r[110],fixture=n in fi))
   prev=r;cur={k:[] for k in ('poll','joy','sw','fire')}
 return rows

def run(c,q):return c.full(q['pre'],q['joy'],q['sw'],q['fire'])
def vb(raw,sw=63):
 c=m.CPU();c.prepare(raw,255,sw,140);c.phase_name='full';c.bank=0;c.pc=m.S[0]['Frame'];c.timer=0;c.visible=False;c.lastws=None;c.maxline=0;c.vislength=0
 while not (c.bank==0 and c.pc==m.S[0]['WaitBlank'] or c.bank==3 and c.pc==m.S[3]['ResultWaitBlank']):
  c.step();assert c.cy<5000
 return c.cy-c.timer+4,c

def put(b,k,v,i=0):b[S[k]-128+i]=v
def get(b,k,i=0):return b[S[k]-128+i]
cal=[];bad=[];anchors=[]
for lane in ('exact_mask','mask_stress_normal','mask_stress_expert','mask_newstress_normal','mask_newstress_expert','verifygame_C_normal_P04_81904','verifygame_C_expert_P04_81904','mask_priority_normal','mask_door_normal'):
 rows=load(V/'runs'/lane);eligible=[q for q in rows if q['n']>3 and q['pre'][64] and not q['pre'][65] and not q['post'][65]]
 candidates=sorted(eligible,key=lambda q:q['p'][0],reverse=True)[:5]+sorted(eligible,key=lambda q:q['p'][1],reverse=True)[:3]+eligible[::max(1,len(eligible)//5)][:5]
 for q in {q['n']:q for q in candidates}.values():
  try:
   c=m.CPU();x=run(c,q);ds=[i+128 for i,(a,b) in enumerate(zip(c.mem[128:256],q['post'])) if a!=b]
   r=dict(lane=lane,n=q['n'],expected=q['p'],modeled=x,diff=ds,fixture=q['fixture'])
   if x[:2]==tuple(q['p']) and not ds:cal.append(r);anchors.append((lane,q))
   else:bad.append(r)
  except Exception as e:bad.append(dict(lane=lane,n=q['n'],error=repr(e)))
(D/'calibration.json').write_text(json.dumps({'pass':cal,'unmatched':bad},indent=2));print('calibrated',len(cal),'unmatched',len(bad),bad[:3],flush=True)
assert any(l=='exact_mask' and q['n']==1240 for l,q in anchors)
# Existing candidate oracle, not claiming new proof: use to target expensive compatible retained prefixes.
cat=json.load(open(V.parent/'dev/src/mask/catalog.json'));paths=cat['paths'];spans=cat['spans']
def setvine(b,k,p,n):
 v=paths[p][:n];y=v[-1][1] if v else 12*k;xs=[x for x,yy in v if yy==y];b[k]=p*16;b[2+k]=n;b[4+k]=p*16+y;b[6+k]=spans.index([min(xs),max(xs)]) if xs else 0

def hit(b,x,y,a):
 dx=[8,-8,0,0,6,6,-6,-6][a];dy=[2,2,12,-8,10,-6,10,-6][a];ax=x+dx;ay=y+dy
 if ax+7<0 or ay+7<0 or ax>=104 or ay>=100:return None
 lo=max(0,ax)//4;hi=min(103,ax+7)//4;top=max(0,ay)//8;bottom=min(99,ay+7)//8
 for row in range(top,bottom+1):
  for k in (1,0):
   for idx,(cx,cy) in enumerate(paths[b[k]//16][:b[2+k]]):
    if cy==row and lo<=cx<=hi:return k,idx
 return None

def threshold(n,i):
 if n<3:return 0 if i==0 else 1
 return 0 if i<(n+2)//3 else (n+2)//3 if i<(2*n+2)//3 else (2*n+2)//3
routine={}
for x in csv.DictReader(open(V/'evidence/routine_cases.csv')):
 p,n,r=map(int,[x['path'],x['length'],x['rng']]);v=int(x['new_choose'])+int(x['new_sync']);k=(p,n)
 if k not in routine or v>routine[k][0]:routine[k]=(v,r)
base=next(q['pre'] for l,q in anchors if l=='exact_mask' and q['n']==1240);r=random.Random(7412026)
results=[];counts=collections.Counter();failures=[];top=[];records=[]
# Standalone VBLANK search: model only. Whole-frame and native selected later.
def test(b,tag,sw=63):
 try:
  v,c=vb(bytes(b),sw);out=bytes(c.mem[128:256]);cut=(out[24]-b[24])&255;rank=(out[32]-b[32])&255;mon=(out[33]-b[33])&255;door=sum(a!=z for a,z in zip(b[77:79],out[77:79]));death=bool(out[65]);counts[tag]+=1
  rec=dict(tag=tag,vb=v,raw=bytes(b).hex(),sw=sw,cut=cut,rank=rank,monster=mon,door=door,dead=death,post=out.hex())
  results.append(rec);return rec
 except Exception as e:failures.append(dict(tag=tag,raw=bytes(b).hex(),error=repr(e)));return None
# 256 RNG substitutions on precise original witness, all other initial bytes unchanged.
for rng in range(256):
 b=bytearray(base);b[21]=rng;test(b,'witness_rng')
# Find actual geometric cuts near both doors and on high-cost retained prefixes, independently from table traversal.
# Limit to one chosen geometry per owner/retained/aim/location class, then vary monster and timer event contexts.
geoms=[]
for p in range(16):
 k=p//8
 for n in sorted(set([len(paths[p]),max(3,len(paths[p])-1),min(len(paths[p]),37),min(len(paths[p]),38)])):
  if n<3:continue
  b=bytearray(base);setvine(b,k,p,n);other=1-k;po=other*8;setvine(b,other,po,len(paths[po]));
  found={}
  for x in (0,1,2,3,14,24,30,40,48,60,72,82,93,94,95,96):
   for y in range(0,89,2):
    for a in range(8):
     h=hit(b,x,y,a)
     if not h or h[0]!=k:continue
     t=threshold(n,h[1]);cost,rng=routine[p,t];door=int((x<3 or x>=94) and 32<=y<57);key=(t,door,a)
     # choose high x (more expensive positioning) among otherwise equivalent geometry.
     if key not in found or x>found[key][0]:found[key]=(x,y,a,h[1],cost,rng)
  for (t,door,a),(x,y,a,h,cost,rng) in found.items():
   geoms.append((cost,door,p,n,k,t,rng,x,y,a,h,bytes(b)))
# select highest routine cost, all door geometries, both owners. Dedup identical geometry.
sel=[];seen=set()
for g in sorted(geoms,reverse=True):
 key=(g[1],g[2],g[5],g[9]);
 if key not in seen and (len(sel)<70 or g[1] and sum(x[1] for x in sel)<60):seen.add(key);sel.append(g)
print('geometry candidates',len(geoms),'selected',len(sel),'door',sum(x[1] for x in sel),flush=True)
for cost,door,p,n,k,t,rng,x,y,a,h,raw in sel:
 b=bytearray(raw);b[12:14]=bytes((x,y));b[21]=rng;b[23]=a;b[19]=0;b[93]=0;b[110]=12;b[56]=128;b[10:12]=b'\0\0';b[14:16]=b'\0\0';b[8:10]=bytes([1,1]);b[94:96]=b'\0\0';b[77:79]=b'\1\1';b[75:77]=b'\0\0';b[69:71]=b'\3\3';b[83:85]=b'\0\0';b[79:81]=bytes([233,233]);b[81:83]=bytes([255,255]);b[85:87]=bytes([0,1]);b[66:69]=bytes([12,59,59]);b[22]=(12*3600+59*60+59)%256
 if t==0:b[10+k]=2
 elif t==(n+2)//3:b[14+k]=16
 # outer one hit, correct no prior damage
 # Choose positions that keep monsters alive and at least initially avoid direct girl overlap.
 far=80 if y<44 else 4;b[71:75]=bytes([0,84,far,far]);test(b,'door_cut' if door else 'dual_cut')
 # Perturb monsters in broad collision neighborhoods, retain source local HP/door invariants.
 for z in range(5):
  q=bytearray(b);ax=x+[8,-8,0,0,6,6,-6,-6][a];ay=y+[2,2,12,-8,10,-6,10,-6][a];
  for j in (0,1):q[71+j]=max(0,min(88,ax+r.randrange(-13,4)));q[73+j]=max(0,min(83,ay+r.randrange(-19,12)));q[85+j]=r.randrange(4)
  test(q,'near_door_cut' if door else 'near_dual_cut')
 # Sound priority and simultaneous door/attack: active channel A and B; sometimes one empty ready to respawn.
 q=bytearray(b);q[94]=0xec;q[95]=10;q[69+1-k]=0;q[75+1-k]=1;test(q,'priority_spawn_cut')
# Search variants of costliest actual diagnostic witness with both monsters near (not arbitrary RAM corruptions).
for z in range(600):
 b=bytearray(base);b[69:71]=b'\3\3';b[75:77]=b'\0\0';b[83:85]=b'\0\0';b[21]=r.randrange(256);b[85:87]=bytes([r.randrange(4),r.randrange(4)])
 for j in (0,1):b[71+j]=max(0,min(88,36+r.randrange(-13,5)));b[73+j]=max(0,min(83,36+r.randrange(-19,12)))
 test(b,'original_dual_near')
# retain exact scored top cases and diverse event combinations (candidate alone); no natural reachability claim.
scored=sorted(results,key=lambda q:q['vb'],reverse=True);selected=[];seen=set()
for q in scored:
 key=(q['tag'],q['cut'],q['rank'],q['monster'],q['door'],q['dead'])
 if len(selected)<12 or key not in seen:
  selected.append(q);seen.add(key)
 if len(selected)>=42:break
# full-phase candidate model on each selected case; use release/no movement during following overscan.
for q in selected:
 b=bytes.fromhex(q['raw']);c=m.CPU();x=c.full(b,255,q['sw'],140);q['full_model']=x;q['full_post']=bytes(c.mem[128:256]).hex()
(D/'targeted_results.json').write_text(json.dumps(dict(counts=dict(counts),search_count=len(results),failures=failures,top=scored[:20],selected=selected,groups={k:{'max':max(q['vb'] for q in results if q['tag']==k),'cut_count':sum(q['cut'] for q in results if q['tag']==k),'door_cut_count':sum(q['door'] and q['cut'] for q in results if q['tag']==k),'both_live':sum(bool(bytes.fromhex(q['raw'])[69] and bytes.fromhex(q['raw'])[70]) for q in results if q['tag']==k)} for k in counts}),indent=2))
# Diagnostic input fixture includes only 117 variable RAM. Both modes; separate fixture file. Validate actual mode and records in native replays.
for mode in ('normal','expert'):
 b=[];meta=[]
 for q in selected:
  z=bytearray.fromhex(q['raw']);z[116]=64 if mode=='expert' else 0
  b.append(z[:117]);meta.append(dict(q,raw=z[:117].hex()))
 (D/f'closure_{mode}.bin').write_bytes(b''.join(b));(D/f'closure_{mode}.tape').write_bytes(bytes([15,1])*(len(b)+40));(D/f'closure_{mode}.json').write_text(json.dumps(meta,indent=2))
print('search',len(results),'errors',len(failures),'selected',len(selected),'peak',scored[0]['vb'],'peak groups',[(k,max(q['vb'] for q in results if q['tag']==k)) for k in counts],flush=True)
