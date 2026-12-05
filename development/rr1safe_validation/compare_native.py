#!/usr/bin/env python3
"""RR1/SAFE sealed replay checker. Observed states, real frame bytes and PCM;
full instruction-bounded bus exception. No general DISASM_NONE waiver."""
import argparse,copy,collections,gzip,hashlib,json,struct,sys,zipfile,io
from pathlib import Path
if not __debug__:raise RuntimeError('assertions mandatory')
H={'original':'55c27a232e360de1e398155a4df8f60d42d7a614ce4be3f6c3dc16935ab3bb3b','candidate':'e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8'}
sha=lambda b:hashlib.sha256(b).hexdigest()
def state(row):
 assert row[0] in ('RR_S','RR_E') and len(row)==9
 return (int(row[1]),*(int(x,16) for x in row[2:8]),int(row[8]))
def read(row):
 assert row[0]=='RR_R' and len(row)==9
 return (int(row[1]),int(row[2],16),int(row[3],16),int(row[4]),int(row[5]),int(row[6]),int(row[7],16),int(row[8],16))
def hole(bank,addr):return (addr&0x1000)!=0 and ((bank==1 and 0x43c<=(addr&0xfff)<=0x53b) or (bank==2 and 0x023<=(addr&0xfff)<=0xba2))
def qualify(groups,rom):
 assert len(groups)==2
 ld,cmp=groups;pre=ld['pre'];post=ld['post'];pc=pre[1];x=pre[3]
 assert pc in (0xf085,0xf0ae) and 0<=x<150 and pre[-1]==1
 assert rom[0x1000+(pc&0xfff):0x1000+(pc&0xfff)+5]==b'\xbd\xd2\xf5\xc5\xa7'
 base=0xf5d2;eff=base+x;cross=(base&255)+x>255;ghost=(base&0xff00)|(eff&255)
 addrs=[pc,pc+1,pc+2]+([ghost] if cross else [])+[eff]
 assert ld['op']==0xbd and [q[1] for q in ld['reads']]==addrs
 assert [q[0] for q in ld['reads']]==list(range(pre[0]+1,pre[0]+1+len(addrs)))
 assert post[0]-pre[0]==len(addrs) and post[1]==pc+3
 assert all(q[3]==q[4]==1 and q[2]==rom[0x1000+(q[1]&0xfff)] and q[7]==q[2] for q in ld['reads'])
 assert [q[5] for q in ld['reads']]==[2048,2048,2048]+([0] if cross else [])+[8]
 assert all(a[7]==b[6] for a,b in zip(ld['reads'],ld['reads'][1:]))
 v=rom[0x1000+(eff&0xfff)]
 assert post[2]==v and post[3:5]==pre[3:5] and post[6:]==pre[6:]
 assert post[5]==((pre[5]&~0x82)|(0x80 if v&128 else 0)|(2 if v==0 else 0))
 assert cmp['pre']==post and cmp['op']==0xc5 and [q[1] for q in cmp['reads']]==[pc+3,pc+4,0xa7]
 assert cmp['post'][0]-cmp['pre'][0]==3 and cmp['post'][1]==pc+5
 assert [q[0] for q in cmp['reads']]==list(range(post[0]+1,post[0]+4))
 assert [q[5] for q in cmp['reads']]==[2048,2048,8]
 assert all(q[3]==q[4]==1 and q[7]==q[2] for q in cmp['reads'])
 assert cmp['reads'][0][6]==v and cmp['reads'][0][2]==0xc5 and cmp['reads'][1][2]==0xa7
 assert all(a[7]==b[6] for a,b in zip(cmp['reads'],cmp['reads'][1:]))
 assert cmp['post'][2]==v and cmp['post'][3:5]==pre[3:5] and cmp['post'][6:]==pre[6:]
 data=cmp['reads'][-1][2];res=(v-data)&255
 assert cmp['post'][5]==((post[5]&~0x83)|(0x80 if res&128 else 0)|(2 if res==0 else 0)|(1 if v>=data else 0))
 norm=[];qualified=[]
 for q in ld['reads']:
  if hole(q[3],q[1]):
   assert cross and q[1]==ghost and q[5]==0 and 46<=x<=105 and ghost==0xf500+x-46
   assert (ghost&0x1fff) not in range(0x1ff0,0x1ffa) and (eff&0x1fff) not in range(0x1ff0,0x1ffa)
   qualified.append(q);norm.append(q[:2]+(0,)+q[3:7]+(0,));continue
  if cross and q[1]==eff and 46<=x<=105:q=q[:6]+(0,)+q[7:]
  norm.append(q)
 assert all(not hole(q[3],q[1]) for q in cmp['reads'])
 assert len(qualified)==int(cross and 46<=x<=105)
 return dict(pc=pc,x=x,pre=pre,post=post,cmp_post=cmp['post'],cycles=len(addrs),hole=qualified,raw=ld['reads']+cmp['reads'],normalized=norm+cmp['reads'])
def controls(group,rom):
 assert qualify(group,rom)['hole']
 out={'positive':True}
 def reject(name,mutate):
  g=copy.deepcopy(group);mutate(g)
  try:qualify(g,rom)
  except (AssertionError,ValueError,TypeError,IndexError):out[name]=True
  else:raise AssertionError(('negative control accepted',name))
 def field(g,i,j,v):r=list(g[0]['reads'][i]);r[j]=v;g[0]['reads'][i]=tuple(r)
 reject('unknown_type',lambda g:field(g,3,5,7));reject('opcode_fetch',lambda g:field(g,3,5,2048));reject('functional_data',lambda g:field(g,3,5,8));reject('wrong_bank',lambda g:field(g,3,3,2));reject('switch_bank',lambda g:field(g,3,4,0));reject('wrong_cycle',lambda g:field(g,3,0,g[0]['reads'][3][0]+1));reject('wrong_address',lambda g:field(g,3,1,g[0]['reads'][3][1]+1));reject('bad_effective',lambda g:field(g,4,2,g[0]['reads'][4][2]^1));reject('missing_effective',lambda g:g[0]['reads'].pop());reject('missing_cmp',lambda g:g.pop());reject('extra_read',lambda g:g[0]['reads'].insert(4,g[0]['reads'][3]));reject('wrong_op',lambda g:g[0].__setitem__('op',0xb9));reject('wrong_following_opcode',lambda g:g[1].__setitem__('op',0xea));reject('wrong_final_a',lambda g:g[0].__setitem__('post',g[0]['post'][:2]+(g[0]['post'][2]^1,)+g[0]['post'][3:]));return out

def analyze(d,n,mode,rom):
 F=[];events=[];ram=[];visible=[];audio=[];writes=[];stack=[];grow=[];poll=[];errors=[];tail=[];markers={};fixtures=[];site=[];holes=[];startup=[];watch=None;group=None;pair=None;last=0;deads=0;mask=0;early_writes=[];ctl=None
 lp=d/'tia.log';reader=lp.open() if lp.exists() else gzip.open(d/'tia.log.gz','rt')
 for l in reader:
  l=l.rstrip('\n');s=l.split(',');tag=s[0];inside=last<n
  if tag in ('SAFE_FORBIDDEN_READ','SAFE_SCRATCH_READ_BEFORE_WRITE','CABIN_INPUT_MISMATCH','CABIN_INPUT_REPLAY_TRAILING_BYTES'):raise AssertionError(l)
  if tag=='SAFE_WATCH':
   assert watch is None and group is None;watch=int(s[1]);assert watch in (1,2)
   if inside:
    if watch==1:assert pair is None
    else:assert pair is not None
   continue
  if tag=='RR_S' and watch:
   assert group is None;group={'pre':state(s),'reads':[],'op':None}
  elif tag=='RR_OP' and watch:
   assert group is not None and group['op'] is None;group['op']=int(s[1],16)
  elif tag=='RR_R' and watch:
   assert group is not None;group['reads'].append(read(s))
  elif tag=='RR_W' and watch:raise AssertionError('write in watched LDA/CMP')
  elif tag=='RR_E' and watch:
   assert group is not None;group['post']=state(s)
   if watch==1:pair=[group]
   elif pair is not None:
    pair.append(group);q=qualify(pair,rom)
    if inside:
     site.append(q)
     if q['hole'] and ctl is None:ctl=controls(pair,rom)
    pair=None
   watch=None;group=None
  if inside and tag=='SAFE_HOLE':holes.append((int(s[1]),int(s[2],16),int(s[3],16),int(s[4]),int(s[5],16),int(s[6]),int(s[7])))
  if inside and tag=='SAFE_GROW_RETURN':deads=3;grow.append((last+1,int(s[1])))
  if inside and tag=='SAFE_SCRATCH_OVERWRITE':
   bit={0xa6:1,0xbb:2}[int(s[3],16)];assert deads&bit;deads&=~bit
  if tag=='HEALTH_TIMINT':poll.append(tuple(map(int,s[1:])))
  if tag=='GR_VISIBLE':
   v=bytes.fromhex(s[1]);assert len(v)==128
   if inside:
    assert len(poll)==1 or last<3;visible.append((last+1,v,deads))
  if tag=='CABIN_FIXTURE':fixtures.append(int(s[1]))
  if tag in ('CABIN_INPUT_COMPLETE','CABIN_GZIP_COMPLETE','CABIN_MASK_COMPLETE'):
   assert tag not in markers;markers[tag]=last
  if tag=='VERIFY_TIA_UPDATED' and inside:
   a,v,cy,clk=map(int,s[1:]);assert 0<=clk<228
   writes.append((last+1,a,v,cy,clk,mask))
   if a==1:mask=v&2
  if tag=='CABIN_AUDIO' and inside:audio.append(l)
  if tag in ('CABIN_BLANK','CABIN_SYNC','CABIN_CLATCH') and (inside or tag=='CABIN_CLATCH' and last==n):events.append(l)
  if tag=='SAFE_STACK' and int(s[1])<=n:stack.append(tuple(map(int,s[1:])))
  if tag=='RR_BOUNDARY' or last<4 and tag.startswith('RR_') and tag!='RR_RESET_BEFORE':startup.append(l)
  if tag=='CABIN_FRAME':
   i,sc=int(s[1]),int(s[2]);v=bytes.fromhex(s[3]);assert i==last+1 and len(v)==128;last=i
   es=errors if i<=n else tail
   if (i==1 and sc not in (29,262)) or (i>1 and sc!=262):es.append([i,'raster',sc])
   if i>3:
    if len(poll)!=2:es.append([i,'phase',len(poll)])
    else:
     vb,os=poll
     if vb[2]!=64 or os[2]!=64 or vb[0]>=os[0] or vb[1]<0 or os[1]<0:es.append([i,'poll_invalid'])
     if vb[1]>2600:es.append([i,'vb_budget',vb[1]])
     if os[1]>2150:es.append([i,'os_budget',os[1]])
     if (vb[3]|os[3])&128:es.append([i,'riot_timeout'])
   if i<=n:F.append((sc,v,tuple(poll),deads))
   poll=[]
 reader.close()
 assert len(F)==n and all(markers.get(t)==n for t in ('CABIN_INPUT_COMPLETE','CABIN_GZIP_COMPLETE','CABIN_MASK_COMPLETE'))
 assert (mode=='fixture' and fixtures==[11]) or (mode=='natural' and not fixtures)
 assert len(stack)==n and all(j==i and (i<=2 or sp>=0xf4) for i,(j,sp,_) in enumerate(stack,1))
 qualified=[(q[0],q[1],q[2],q[3],s['pc'],s['x'],1) for s in site for q in s['hole']]
 assert holes==qualified,('hole ledger mismatch',len(holes),len(qualified))
 expected=[[11,'os_budget',2153]] if mode=='fixture' else []
 assert errors==expected,errors[:10]
 assert [i for i,*_ in visible if i>3]==list(range(4,n+1))
 return dict(F=F,visible=visible,writes=writes,audio=audio,events=events,stack=stack,grow=grow,site=site,holes=holes,controls=ctl,startup=startup,tail=tail,tail_frames=last-n,errors=errors,max_vb=max(f[2][0][1] for f in F[3:]),max_os=max(f[2][1][1] for f in F[3:]))
def capture(d,n):
 a=gzip.open(d/'native-frames.gz','rb');b=gzip.open(d/'p1-mask.gz','rb');assert a.read(4)==struct.pack('<I',51200)
 h=hashlib.sha256();m=hashlib.sha256();p=hashlib.sha256();old=None
 for i in range(1,n+1):
  header=a.read(24);maskid=b.read(8);raw=a.read(51200);mask=b.read(51200)
  assert len(raw)==len(mask)==51200 and set(mask)<={0,1}
  j,cy,sample=struct.unpack('<QQQ',header);assert j==i==struct.unpack('<Q',maskid)[0]
  if old:assert cy-old[0]==19912 and sample-old[1]==524
  old=cy,sample;h.update(raw);m.update(mask);p.update(header)
 assert a.read(1)==b.read(1)==b'';a.close();b.close();pcm=(d/'native-audio.s16').read_bytes();assert len(pcm)>=sample*2 and len(pcm)%2==0
 return {'pixels':h.hexdigest(),'mask':m.hexdigest(),'periods':p.hexdigest(),'pcm':sha(pcm[:sample*2]),'samples':sample}
def main(E,n,mode,lane):
 out={};arms=[];caps=[]
 for name,hashv in H.items():
  d=E/name;rom=(d/'loaded.bin').read_bytes();assert sha(rom)==hashv
  assert (d/'receipt.bin').read_bytes()==(E/'tape.bin').read_bytes()
  L=analyze(d,n,mode,rom);C=capture(d,n);arms.append(L);caps.append(C)
  out[name]={**C,'max_vb':L['max_vb'],'max_os':L['max_os'],'stack_max':max(255-s[1] for s in L['stack'][2:]),'timing_errors':L['errors'],'tail_errors':L['tail'],'tail_frames':L['tail_frames'],'absolute_no_read':'FAIL' if L['holes'] else 'PASS','functional_read':'PASS','watched_pairs':len(L['site']),'holes':len(L['holes']),'grow':len(L['grow']),'controls':L['controls']}
  with gzip.open(E/(name+'-bus.json.gz'),'wt') as f:json.dump(L['site'],f)
 a,b=arms;assert caps[0]==caps[1],'pixels/mask/PCM mismatch'
 # Exclude only documented dead scratch and reserved stack residue. Visible RAM may still contain dead scratch before PrepRows.
 diffs=collections.Counter();savings=[];worst=[]
 def equal_ram(ra,rb,da,db,label):
  assert da==db; allowed=set(range(0xf5,0x100))|({0xa6} if da&1 else set())|({0xbb} if da&2 else set())
  # Probe=$AB, proven dead by model from GrowBlocked return to bank0 PrepRows.
  if label[0]=='visible' and da==3:allowed.add(0xab)
  d={i+128 for i,(x,y) in enumerate(zip(ra,rb)) if x!=y};assert d<=allowed,(label,sorted(d),allowed);diffs.update(hex(i) for i in d)
 for i,(x,y) in enumerate(zip(a['F'],b['F']),1):
  assert x[0]==y[0];equal_ram(x[1],y[1],x[3],y[3],('frame',i));assert x[3]==y[3]==0 or i<4
  if i>3:
   av,ao=x[2];bv,bo=y[2];assert ao==bo,(i,ao,bo);assert av[2:]==bv[2:];assert av[1]>=bv[1] and av[0]-bv[0]==av[1]-bv[1];savings.append((i,av[1],bv[1],av[1]-bv[1],ao[1]))
 assert len(a['visible'])==len(b['visible'])
 for x,y in zip(a['visible'],b['visible']):assert x[0]==y[0];equal_ram(x[1],y[1],x[2],y[2],('visible',x[0]))
 assert a['events']==b['events'] and a['audio']==b['audio'],'sync/blank/collision/audio mismatch'
 assert len(a['writes'])==len(b['writes']);changed=[];visible_count=0;maxdelta=0
 for x,y in zip(a['writes'],b['writes']):
  assert x[:3]==y[:3] and x[5]==y[5],(x,y)
  if x[3:5]!=y[3:5]:
   assert x[5]==2 and x[1] not in range(0x15,0x1b),(x,y)
   # WSYNC itself can move later within the same line without changing the
   # next scanline boundary; check actual color-clock positions and line start.
   if y[3]>x[3]:assert x[1]==2 and x[3]*3-x[4]==y[3]*3-y[4],(x,y)
   changed.append((x,y));maxdelta=max(maxdelta,x[3]-y[3])
  if x[5]==0:visible_count+=1;assert x==y
 # Match each qualified natural LDA/CMP pair apart from legal VBLANK start times; actual bus/read values are unchanged in RR1 and SAFE.
 assert len(a['site'])==len(b['site'])
 def relative(q):
  start=q['pre'][0];return (q['pc'],q['x'],q['pre'][1:],q['post'][1:],q['cmp_post'][1:],[(r[0]-start,*r[1:]) for r in q['raw']])
 assert all(relative(x)==relative(y) for x,y in zip(a['site'],b['site']))
 # Startup dump and initial full instruction trace exact under same seed; fixed seed log excludes initial wall-clock seed.
 dumps=[p.name for p in (E/'original').glob('reset-*.bin')];assert dumps
 for d in dumps:assert (E/'original'/d).read_bytes()==(E/'candidate'/d).read_bytes(),d
 assert a['startup']==b['startup'],'startup raw trace mismatch'
 positive=[x for x in savings if x[3]]
 if lane=='B':assert out['original']['max_os']==1912 and savings[2957-4][1:]==(2302,1922,380,338)
 if lane=='reachable':assert out['original']['max_os']==2023
 out.update(lane=lane,frames=n,ram_diffs=dict(diffs),changed_tia_write_times=len(changed),max_tia_advance=maxdelta,unchanged_visible_writes=visible_count,exact_audio_events=len(a['audio']),saving_frames=len(positive),savings=[min(x[3] for x in positive),max(x[3] for x in positive)] if positive else None,peak=max(savings,key=lambda x:x[1]),status='TARGETED_DIFFERENTIAL_PASS',startup_dump_files=len(dumps),historical_absolute_no_read='FAIL',synthetic_timing='FAIL' if mode=='fixture' else 'PASS')
 (E/'result.json').write_text(json.dumps(out,indent=2));(E/'tia-time-delta.json').write_text(json.dumps(changed));(E/'per-frame-timing.json').write_text(json.dumps(savings));print('SAFE_DIFF',json.dumps(out))
if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4])
