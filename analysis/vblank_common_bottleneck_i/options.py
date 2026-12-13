"""Read-only arithmetic/trace proposals. Never assembles or modifies a game image."""
import profile as p,json,itertools,math,collections,random
D=p.D;m=p.m;S=m.S;s=S[3];R=lambda b,n,i=0:m.ROM[b*4096+(S[b][n]&4095)+i]
def axe(y,ph,d):
 row=R(3,'CLARowSel',R(3,'CLAYClass',y)+ph);idx=R(3,'CLARowOff',row)+d;v=R(3,'CLAData0' if row<9 else 'CLAData1',idx);return R(3,'CLADictLo',v)+256*R(3,'CLADictHi',v)
def body(y,ctx,d):
 cl=R(1,'CLClassY',y);off=R(1,'CLClassOff',cl)+d;v=R(1,'CLMap0' if cl<8 else 'CLMap1',off);id=R(1,'CLVec'+str(ctx//4),v+ctx%4);return R(1,'CLDictLo',id)+256*R(1,'CLDictHi',id)
amin=[99]*15; bmin=[99]*15;ae=0;be=0;special=set()
for y,ph,d in itertools.product(range(84),range(3),range(26)):
 mask=axe(y,ph,d)
 for x in range(15):
  bit=bool(mask&(1<<x));assert not(bit and x+d>=36);assert not(bit and d<2 and y not in (24,25));ae+=1
  if bit and d<2:special.add(y)
for y,ctx,d in itertools.product(range(84),range(12),range(30)):
 mask=body(y,ctx,d)
 for x in range(15):
  if mask&(1<<x):bmin[x]=min(bmin[x],d)
  be+=1
for y,ctx,d in itertools.product(range(84),range(12),range(30)):
 assert all(not(body(y,ctx,d)&(1<<x)) for x in range(15) if d<bmin[x])
# Interval dictionary: empty entry encoded lo=255,hi=0. Only carry/hit contract.
intervals=[]
for i in range(7):
 mask=R(3,'CLADictLo',i)+256*R(3,'CLADictHi',i);xs=[x for x in range(15) if mask&(1<<x)];lo=min(xs,default=255);hi=max(xs,default=0);assert all(bool(mask&(1<<x))==(lo<=x<=hi) for x in range(15));intervals.append([lo,hi])
# P4b: exhaustive signed raw origin and clip formula as frozen CLAttackRectX.
def signed(v):return v-256 if v>=128 else v
def clip(v,limit):
 if v< -7 or v>=limit:return None
 a=max(0,v);z=min(limit-1,v+7);return a,z-a
pcases=0;interior=0
for x,y,a in itertools.product(range(97),range(89),range(8)):
 dx=x+signed(R(3,'AxeDX',a));dy=y+signed(R(3,'AxeDY',a));u=clip(dx,104);v=clip(dy,100);pcases+=1
 if u and v and u[1]==v[1]==7:
  assert (u[0],v[0])==(dx,dy);interior+=1
# DoorTouch original versus one possible door on legal X/Y. 4 open masks.
doorcases=0
for x,y,mask in itertools.product(range(97),range(89),range(4)):
 orig=[i for i in (1,0) if mask&(1<<i) and 32<=y<57 and abs(x-(96*i))<3];sel=0 if x<3 else 1 if x>=94 else None
 new=[sel] if sel is not None and mask&(1<<sel) and 32<=y<57 else []
 assert orig==new;doorcases+=1
# Check actual routine on randomized valid RAM, same unmodified PlaySfx replay and saturating timer.
vs=json.load(open(D/'results/profiles.json'));rng=random.Random(44);door_native_model=0
for k in range(1024):
 r=bytearray.fromhex(vs['normal_11']['pre']);x=rng.choice([0,1,2,3,93,94,95,96,rng.randrange(97)]);y=rng.randrange(89);r[s['GirlX']-128]=x;r[s['GirlY']-128]=y
 for i in range(2):
  for n,a in [('DoorOpen',rng.randrange(2)),('HP',rng.randrange(6)),('DoorTimer',rng.randrange(256))]:r[s[n]+i-128]=a
 r[s['SndA']-128]=rng.randrange(256);r[s['SndB']-128]=rng.randrange(256)
 c=m.CPU();c.prepare(bytes(r));c.call('CLDoorFast',0,0,0,3)
 z=m.CPU();z.prepare(bytes(r));sel=0 if x<3 else 1 if x>=94 else None
 if sel is not None and 32<=y<57 and r[s['DoorOpen']+sel-128]:
  z.mem[s['DoorOpen']+sel]=0;z.call('PlaySfx',sel,0,4,3)
  if not r[s['HP']+sel-128]:z.mem[s['DoorTimer']+sel]=min(255,r[s['DoorTimer']+sel-128]+22)
 assert c.mem[128:245]==z.mem[128:245] and [(a,v) for a,v,t in c.writes]==[(a,v) for a,v,t in z.writes];door_native_model+=1
# Catalogue proof for a guaranteed starting row in SyncTip; no changed ROM.
paths=json.load(open(D/'core/src/combined/catalog.json'))['paths'];mx=[max(R(1,'Entries',i*16+(d if i<8 else 12-d)) for i in range(16)) for d in range(11)]
safe=[max([d for d,e in enumerate(mx) if e<L],default=0) for L in range(51)];cache_checks=0;full_nonzero=0
for i,path in enumerate(paths):
 for L in range(len(path)+1):
  row=path[L-1][1] if L else (12 if i>=8 else 0)
  for y in range(13):
   if (y>row if i>=8 else y<row):
    assert R(1,"FullRows",i*16+y)!=0;full_nonzero+=1
for i,path in enumerate(paths):
 for L in range(len(path)+1):
  if not L:continue
  dist=path[L-1][1] if i<8 else 12-path[L-1][1];assert safe[L]<=dist
  d=safe[L]
  while R(1,'Entries',i*16+(d+1 if i<8 else 11-d))<L:d+=1
  assert d==dist;cache_checks+=1
# Mask129 specialization and general cyclic oracle. All multi masks (not just actual catalogue masks).
altchecks=0
for mask in range(1,256):
 for st in range(8):
  ref=next((st+i)%8 for i in range(8) if mask&(1<<((st+i)%8)))
  tail=mask&(255<<st);v=tail or mask;lsb=(v&-v).bit_length()-1;assert lsb==ref
  if mask==129:assert (0 if st==0 else 7)==ref
  altchecks+=1
# Exact witness spans from unchanged traces. Projected instruction costs are explicit assumptions.
rect=json.load(open(D/'results/rect_study.json'))['witness'];out={}
for key,v in vs.items():
 ins=v['ins'];g=lambda i,n,o=0:bytes.fromhex(i['ram'])[s[n]+o-128]
 def sites(bank,pc):return [i for i in ins if i['b']==bank and i['pc']==pc]
 def following(i,bank,pc):return next(z for z in ins if z['t']>i['t'] and z['b']==bank and z['pc']==pc)
 a4=0;ag=0;ag4=0;ax=[];bodyg=0;bs=[]
 for i in sites(3,0xfc2e):
  # A still biased Y; Ptr+1 stored. Exact normalized X at CLARun.
  d=i['regs'][0];slot=i['regs'][1];y=g(i,'MonsterY',slot);j=following(i,3,s['CLARun']);k=following(j,3,s['CLANext']);u=g(j,'Ptr');assert d==g(i,'Ptr',1)
  old=k['t']-i['t'];old4=k['t']-j['t'];s4=old4-13 if u+d>=36 else -12
  # d>=2 pass 5; d<2 exceptional Y24 pass 13, Y25 pass 16; else reject17.
  reject=d<2 and y not in (24,25);cost=5 if d>=2 else 13 if y==24 else 16 if y==25 else 17
  sa=old-cost if reject else -cost
  a4+=s4;ag+=sa;ag4+=sa+(0 if reject else s4);ax.append(dict(u=u,d=d,y=y,slot=slot,old=old,old4=old4,p4a=s4,early=sa))
 for i in sites(1,S[1]['CLBRun']):
  j=following(i,1,S[1]['CLBodyNext']);u=g(i,'Tmp');d=g(i,'Tmp2');reject=d<bmin[u];old=j['t']-i['t'];save=old-21 if reject else -16;bodyg+=save;bs.append(dict(u=u,d=d,old=old,save=save))
 p4bs=sites(3,s['CLAttackRectX']);i=p4bs[-1];assert g(i,'SkipGrow')==1 and g(i,'RectW')==g(i,'RectH')==7 and i['regs'][1]==g(i,'SwingAim');assert g(i,'Aim')==g(i,'SwingAim')
 # old JSR + routine 61; guarded copies 30 (placement conditional).
 p4b=31
 door=0
 if sites(3,s['DoorTouch']):
  c=next(c for c in v['calls'] if c['target_name']=='CLDoorFast');door=c['inclusive']-112
 alt=0;alt_generic=0
 z=sites(1,S[1]['AltLoop'])
 if z:
  i=z[0];j=following(i,1,S[1]['AltOrdinal']);assert g(i,'Tmp')==129 and i['regs'][2]==1
  old=j['t']-i['t']+6 # include STA Tmp and LDY Candidate before first loop
  alt=old-17;alt_generic=old-41
 i=sites(1,S[1]['SyncTip'])[0];L=g(i,'Length',i['regs'][1]);d=safe[L];loop=sites(1,S[1]['SyncRow']);assert len(loop)>=d
 # packed safe distance start adds 12 cycles on upper, 21 lower.
 ss=(loop[d]['t']-loop[0]['t'] if d else 0)-12 if i['regs'][1]==0 else 13*d-21
 # L: local exact row-loop algebra, no additional bank transitions.
 # 2c per CLC removal; 5c per full-path JMP+BEQ eliminated; partial path costs +3.
 # Move QY store to terminal row, CPY/INY/BCC on advance with DEY on miss.
 start=sites(1,S[1]['RectService'])[0]['t'];end=sites(1,S[1]['CaptureHitIndex'])[0]['t']
 rr=[i for i in ins if i['b']==1 and start<=i['t']<end];nrow=sum(i['pc']==S[1]['RectRow'] for i in rr);nupper=sum(i['pc']==S[1]['RectUpper'] for i in rr)
 nfull=sum(i['pc'] in (0xf076,0xf09f) for i in rr);npartial=sum(i['pc'] in (S[1]['RectLowerPartial'],S[1]['RectUpperPartial']) and following(i,1,S[1]['RectLowerCode'] if i['pc']==S[1]['RectLowerPartial'] else S[1]['RectUpperCode'])['regs'][0]!=0 for i in rr)
 local=2*(nrow+nupper+1)+5*nfull-3*npartial+5*(nrow-1)
 savings=dict(L=local,P4a=a4,P4b=p4b,A=ag,Aplus=ag4,B=bodyg,D=door,R=rect[key]['saving'],M=alt,N=alt_generic,S=ss)
 old=v['pred'][0];arr,rel,_=v['waits'][0]
 def vb(n):return old+76*math.ceil((arr-n-rel)/76)
 out[key]=dict(base=old,arrival=arr,release=rel,work=old-sum(w[2] for w in v['waits']),needHard=arr-(rel-76*math.ceil((old-2600)/76)),needStretch=arr-(rel-76*math.ceil((old-2400)/76)),axe=ax,body=bs,savings=savings,individual={n:vb(k) for n,k in savings.items()})
# Explicit disjoint proposals only; placement NOT inferred from this arithmetic.
ks=['Aplus','B','D','R','L','P4b','M','N','S'];comb=[]
for n in range(1,len(ks)+1):
 for names in itertools.combinations(ks,n):
  if ('L' in names and 'R' in names) or ('M' in names and 'N' in names):continue
  vals={};work={}
  for key,v in out.items():
   t=sum(v['savings'][k] for k in names);vals[key]=v['base']+76*math.ceil((v['arrival']-t-v['release'])/76);work[key]=t
  comb.append(dict(names=names,work=work,vb=vals,maxVB=max(vals.values()),minSaving=min(work.values()),bank1_conflict='S' in names and ('B' in names or 'M' in names or 'N' in names)))
res=dict(axe_bits=ae,exceptions=sorted(special),intervals=intervals,body_bits=be,body_min=bmin,p4b_geometry=pcases,p4b_interior=interior,door_geometry=doorcases,door_frozen_model=door_native_model,sync_max=mx,safe_start=safe,sync_prefix_checks=cache_checks,full_nonzero=full_nonzero,alt_bit_checks=altchecks,witnesses=out,combinations=comb)
(D/'results/options.json').write_text(json.dumps(res,indent=2));print('PROOFS',ae,be,pcases,interior,doorcases,door_native_model,cache_checks,altchecks,intervals,bmin,mx)
for k,v in out.items():print(k,v['savings'],v['individual'],'need',v['needHard'],v['needStretch'])
print('minimum hard',[(c['names'],c['maxVB'],c['minSaving']) for c in comb if c['maxVB']<=2600 and len(c['names'])==min(len(x['names']) for x in comb if x['maxVB']<=2600)])
print('stretch',[(c['names'],c['maxVB'],c['minSaving'],c['bank1_conflict']) for c in comb if c['maxVB']<=2400])
