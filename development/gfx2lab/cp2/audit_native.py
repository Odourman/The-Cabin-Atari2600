import gzip,struct,numpy as np,sys,json,collections,itertools,hashlib
from pathlib import Path
D=Path(__file__).parent
cat=json.loads((D/'cp1/restore/fullgame/catalog.json').read_text());paths=cat['paths']; spans=[tuple(s) for s in cat['spans']]
def stream(p):
 p=Path(p); f=gzip.open(p/'native-frames.gz','rb'); m=gzip.open(p/'p1-mask.gz','rb'); assert struct.unpack('<I',f.read(4))[0]==51200; ev=[];tim=[];ws=[];bl=[];stack=0;vis=None;guards=collections.Counter();fixture=None;prev=0
 for line in gzip.open(p/'tia.log.gz','rb'):
  t=line.rstrip().split(b',');k=t[0]
  if k==b'VERIFY_TIA_UPDATED':ev.append(tuple(map(int,t[1:5])))
  elif k==b'HEALTH_TIMINT':tim.append(tuple(map(int,t[1:5])))
  elif k==b'H5_RESUME':ws.append(tuple(map(int,t[1:3])))
  elif k==b'CABIN_BLANK':bl.append(tuple(map(int,t[1:4])))
  elif k==b'SAFE_STACK':stack=max(stack,255-int(t[2]))
  elif k==b'GR_VISIBLE':vis=bytes.fromhex(t[1].decode())
  elif k in (b'H5_GUARD_FAIL',b'P2_GUARD_FAIL',b'SAFE_OVERFLOW',b'SAFE_UNDERFLOW',b'SAFE_HOLE'):guards[k.decode()]+=1
  elif k==b'H5_FIXTURE_READBACK':fixture=(int(t[1]),bytes.fromhex(t[2].decode()))
  elif k==b'CABIN_FRAME':
   idx,cy,sm=struct.unpack('<QQQ',f.read(24));assert idx==int(t[1])==struct.unpack('<Q',m.read(8))[0];a=np.frombuffer(f.read(51200),dtype='u1').reshape(320,160);pm=np.frombuffer(m.read(51200),dtype='u1').reshape(320,160)
   w=[];n=0;vw=0
   for x,y in zip(bl,bl[1:]):
    if x[0]==0 and y[0]==2 and y[1]-x[1]>7600:
     w=[(i,j) for i,j in ws if x[1]<=i<y[1]]; n=len(w);vw=(y[1]-x[1])//76;break
   work=max((a[0]-b[1] for b,a in zip(w,w[1:])),default=0); gap=max((a[1]-b[1] for b,a in zip(w,w[1:])),default=0)
   yield dict(idx=idx,cy=cy,delta=cy-prev,lines=int(t[2]),ram=bytes.fromhex(t[3].decode()),a=a,p1=pm,vis=vis,events=ev,timers=tim,work=work,gap=gap,visible=vw,ws=n,stack=stack,guards=dict(guards),fixture=fixture)
   prev=cy;ev=[];tim=[];ws=[];bl=[];stack=0;vis=None;guards=collections.Counter();fixture=None
 assert not f.read(1) and not m.read(1)

def oracle(v,a):
 out=np.zeros_like(a,dtype=bool)
 if not v or not v[0xc0-128]:return out
 # Result screen only after death count reaches 72; renderer still used for earlier falling/blinking.
 if v[0xc1-128]>=72:return out
 for owner in range(2):
  base,L,lim,partial=v[owner],v[2+owner],v[4+owner],v[6+owner];i=base//16
  assert 0<=i<16 and L<=len(paths[i])
  for x,y in paths[i][:L]:
   if 2<=y<=10 and x<=20:
    for r in (2,4,6):out[78+y*8+r,28+x*4:32+x*4]=True
 return out & (a==42)

def audit(p,q,fixture=False):
 cnt=collections.Counter();maxima={k:collections.Counter() for k in ('base','candidate')};reg=collections.Counter();changed=[];errors=[];states=set();pref=set();doors=set();actors=set();contexts=set();actual_fixture=[];expected_fixture=Path(fixture).read_bytes() if fixture else b'';expected_n=len(expected_fixture)//117 if fixture else 0; before=[];after=[];maxpair=set();
 for x,y in itertools.zip_longest(stream(p),stream(q)):
  assert x and y and x['idx']==y['idx'];i=x['idx'];cnt['captures']+=1
  if x['fixture'] or y['fixture']:
   assert x['fixture']==y['fixture'];j,raw=x['fixture'];assert raw==expected_fixture[(j-11)*117:(j-10)*117];actual_fixture.append(j)
  if i<=3:cnt['startup']+=1;continue
  cnt['mature']+=1;v=x['vis'];a=x['a'];b=y['a'];mask=oracle(v,a);exp=a.copy();exp[mask]=198;bad=(exp!=b);d=(a!=b);p1=int(np.count_nonzero(x['p1']!=y['p1']));rd=[k+128 for k,(a0,b0) in enumerate(zip(x['ram'],y['ram'])) if a0!=b0];
  cnt['expected_added']+=int(mask.sum());cnt['actual_added_green']+=int(((a==42)&(b==198)).sum());cnt['outside_or_missing_pixels']+=int(bad.sum());cnt['p1_xor']+=p1;cnt['ram_diff_frames']+=bool(rd);cnt['visible_state_diff_frames']+=x['vis']!=y['vis'];cnt['changed_frames']+=bool(d.any());cnt['green_base']+=int((a==198).sum());cnt['green_candidate']+=int((b==198).sum());cnt['added_adjacencies']+=int(((b[:-1]==198)&(b[1:]==198)).sum())-int(((a[:-1]==198)&(a[1:]==198)).sum())
  if v and v[0xc0-128] and v[0xc1-128]<72:
   z=(v[0]//16,v[1]//16,v[2],v[3]);states.add(z);pref.update([(z[0],z[2]),(z[1],z[3])]);doors.add(tuple(v[0xcd-128:0xcf-128]));actors.add((v[0x9d-128],v[0xe2-128]));contexts.add(tuple(v[0xc5-128:0xc7-128]));
   if v[2]+v[3]==62:maxpair.add(z)
  for k,t in [('base',x),('candidate',y)]:
   for field in ('work','gap','stack','visible','ws'):maxima[k][field]=max(maxima[k][field],t[field])
   cnt[k+'_raster_bad']+=int(t['lines']!=262 or t['delta']!=19912 or t['work']>76 or t['gap']>76 or t['visible']!=192)
   if len(t['timers'])==2:
    for name,val,cap in zip(('vb','os'),t['timers'],(2600,2150)):
     maxima[k][name]=max(maxima[k][name],val[1]);cnt[k+'_timer_bad']+=int(val[1]>cap or val[2]!=64 or val[3]&128!=0)
   else:cnt[k+'_timer_count_non2']+=1
   for g,n in t['guards'].items():cnt[k+'_'+g]+=n
  r0=collections.Counter((r,val,t-x['cy'],hc) for r,val,t,hc in x['events'] if r!=2);r1=collections.Counter((r,val,t-y['cy'],hc) for r,val,t,hc in y['events'] if r!=2)
  for (r,_,_,_),n in (r0-r1).items():reg['removed',r]+=n
  for (r,_,_,_),n in (r1-r0).items():reg['added',r]+=n
  if len(errors)<30 and (bad.any() or p1 or rd or x['lines']!=y['lines'] or y['work']>76):
   yy,xx=np.where(bad); errors.append({'idx':i,'state':list(v[:8]) if v else None,'bad':int(bad.sum()),'bounds':[int(min(xx)),int(max(xx)),int(min(yy)),int(max(yy))] if len(xx) else None,'transitions':[(int(c),int(d),n) for (c,d),n in collections.Counter(zip(exp[bad].tolist(),b[bad].tolist())).most_common(10)],'p1':p1,'ramdiff':rd,'lines':[x['lines'],y['lines']],'work':y['work']})
  if i%5==0 or (d.any() and len(changed)<20):before.append(a.copy());after.append(b.copy());changed.append(i)
 result={'counts':dict(cnt),'maxima':{k:dict(v) for k,v in maxima.items()},'fixture_readbacks':len(actual_fixture),'expected_fixtures':expected_n,'distinct_visible_joint_states':len(states),'visible_prefixes':len(pref),'max_joint_witnesses':[list(x) for x in sorted(maxpair)],'doors':[list(x) for x in sorted(doors)],'actor_ink_mask_pairs':[list(x) for x in sorted(actors)],'hp_contexts':[list(x) for x in sorted(contexts)],'tia_non_wsync_delta':[[k[0],k[1],v] for k,v in sorted(reg.items())],'errors_first30':errors,'audio_sha256':[hashlib.sha256((Path(z)/'native-audio.s16').read_bytes()).hexdigest() for z in (p,q)],'audio_identical':(Path(p)/'native-audio.s16').read_bytes()==(Path(q)/'native-audio.s16').read_bytes()}
 # output native sampled images (video presentation only)
 np.savez_compressed(D/(Path(q).name+'-sample.npz'),before=np.array(before),after=np.array(after),indices=np.array(changed));(D/(Path(q).name+'-audit.json')).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':audit(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else False)
