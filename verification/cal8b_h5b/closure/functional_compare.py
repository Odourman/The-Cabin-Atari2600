#!/usr/bin/env python3
"""Fail-closed independent H5B comparator. Captured interval only; no inferred native resume.
Strict and functional TIA results remain separate. Use --legacy for audit only, never acceptance.
"""
import argparse,collections,copy,gzip,hashlib,itertools,json,struct,sys
from pathlib import Path
H={'base':'d21b2395707df357815db17c08417f669c93ceb5c42084974e55783490b117f0','h5':'2f580c04dc607fd5d2760a34bf135ef178fd9d54563bf90c2ce6ceb86b95dd0f'}
NAMES={(3,0xf877):'H5Gate',(2,0xf023):'H5Dual',(2,0xf037):'H5MoveGirl',(2,0xf12c):'H5MonsterAlive',(2,0xf154):'H5Chase',(2,0xf221):'H5Sweep',(2,0xf23d):'H5Rect',(2,0xf289):'H5FullWindow',(2,0xf309):'H5RectLowerPartial',(2,0xf31d):'H5RectUpperPartial',(2,0xf139):'H5GRStunService',(2,0xf151):'H5KnockAdvance',(2,0xf1ee):'H5MonsterBlocked',(1,0xf43c):'H5CLService'}
sha=lambda b:hashlib.sha256(b).hexdigest()

def check(cond,reason,errors):
 if not cond: errors.append(reason)

def frame_events():return dict(tia=[],audio=[],visible=[],poll=[],bank=[],calls=[],resume={},pre={},reads=[],riot=[],guard=[],fixture=[],readback=[],start=[])

def events(path,n,legacy=False):
 f=frame_events();idx=0;last_vblank=None;last_vblank_cycle=None
 with gzip.open(path,'rt') as fp:
  for ln in fp:
   s=ln.strip().split(',');t=s[0]
   if t=='VERIFY_TIA_UPDATED':
    z=tuple(map(int,s[1:]));assert len(z)==4
    f['tia'].append(z)
    if z[0]==1:
     # Independent reconstruction from prior full write; new observer records active shadow too.
     f['pre'].setdefault(z[2],(last_vblank,z[1],last_vblank_cycle));last_vblank=z[1];last_vblank_cycle=z[2]
   elif t=='H5_VBLANK_PRE':
    cy,old,new=map(int,s[1:]);f['pre'][cy]=(old,new,last_vblank_cycle if last_vblank_cycle!=cy else None)
   elif t=='H5_RESUME':
    if len(s)==3:
     a,b=map(int,s[1:]);assert a not in f['resume'];f['resume'][a]=b
    # Earlier observer logged pre-fetch PC before handleHalt. Never accept it as actual resume.
   elif t=='H5_READ':f['reads'].append(tuple(map(int,s[1:])))
   elif t=='H5_RIOT_INPUT':f['riot'].append(tuple(map(int,s[1:])))
   elif t=='CABIN_AUDIO':f['audio'].append(tuple(s[1:]))
   elif t=='GR_VISIBLE':f['visible'].append(bytes.fromhex(s[1])[:117])
   elif t=='HEALTH_TIMINT':f['poll'].append(tuple(map(int,s[1:])))
   elif t=='QUAL_BANK':f['bank'].append((int(s[1]),int(s[2]),int(s[3]),int(s[4],16),int(s[5])))
   elif t=='H5_CALL':f['calls'].append((int(s[1]),int(s[2]),int(s[3],16)))
   elif t=='CABIN_FIXTURE':f['fixture'].append(int(s[1]))
   elif t=='H5_FIXTURE_READBACK':f['readback'].append((int(s[1]),s[2]))
   elif t=='H5_TAPE_START':f['start'].append(s[1:])
   elif t in ('SAFE_FORBIDDEN_READ','SAFE_SCRATCH_READ_BEFORE_WRITE','CABIN_INPUT_MISMATCH','CABIN_INPUT_REPLAY_TRAILING_BYTES'):f['guard'].append(ln.strip())
   elif t=='CABIN_FRAME':
    idx+=1;assert int(s[1])==idx
    f['id']=idx;f['lines']=int(s[2]);f['ram']=bytes.fromhex(s[3]);assert len(f['ram'])==128
    cl=next(fp).strip().split(',');assert cl[:2]==['CABIN_CLATCH',str(idx)];f['latches']=tuple(map(int,cl[2:]))
    st=next(fp).strip().split(',')
    if st[0]=='H5_CLATCH_ALL':
     assert int(st[1])==idx;f['all_latches']=tuple(map(int,st[2:]));st=next(fp).strip().split(',')
    else:f['all_latches']=None
    assert st[:2]==['SAFE_STACK',str(idx)];f['stack']=int(st[2]);f['dead_scratch']=int(st[3]);yield f
    if idx==n:
     # Complete files closed by native observer. Read bounded marker prefix, not unbounded post-capture activity.
     markers=set()
     for line in itertools.islice(fp,100):
      tag=line.split(',')[0].strip();markers.add(tag)
      if {'CABIN_GZIP_COMPLETE','CABIN_MASK_COMPLETE','CABIN_INPUT_COMPLETE'}<=markers:break
     assert {'CABIN_GZIP_COMPLETE','CABIN_MASK_COMPLETE','CABIN_INPUT_COMPLETE'}<=markers,markers
     return
    f=frame_events()
 raise AssertionError(('incomplete trace',path,idx,n))

def captured(d,n,legacy=False):
 with gzip.open(d/'native-frames.gz','rb') as f,gzip.open(d/'p1-mask.gz','rb') as m,open(d/'native-audio.s16','rb') as a:
  size,=struct.unpack('<I',f.read(4));assert size==51200
  prevcy=0;prevsample=0
  for e in events(d/'tia.log.gz',n,legacy):
   idx,cy,sample=struct.unpack('<QQQ',f.read(24));assert idx==e['id']==struct.unpack('<Q',m.read(8))[0]
   raw=f.read(size);mask=m.read(size);assert len(raw)==len(mask)==size and max(mask)<=1
   pcm=a.read(2*(sample-prevsample));assert len(pcm)==2*(sample-prevsample)
   e.update(frame_cycle=cy,sample_index=sample,period=cy-prevcy,sample_delta=sample-prevsample,pixels=sha(raw),mask=sha(mask),pcm=sha(pcm))
   prevcy=cy;prevsample=sample;yield e
  assert not f.read(1) and not m.read(1)

def timing(f):
 errs=[];i=f['id'];p=f['poll'];v=f['tia'];r=f['resume']
 if i>1:
  check(f['lines']==262,'scanlines',errs);check(f['period']==19912,'period',errs);check(f['sample_delta']==524,'sample_period',errs)
 if i>3:
  check(len(p)==2,'poll_count',errs)
  if len(p)==2:
   check(p[0][0]<p[1][0] and p[0][2]==p[1][2]==64,'timer_order_divider',errs)
   check(not (p[0][3]&128 or p[1][3]&128),'timer_already_expired',errs)
   check(p[0][1]<=2600,'VB_budget',errs);check(p[1][1]<=2150,'OS_budget',errs)
  check(len(f['visible'])==1,'visible_checkpoint',errs);check(244<=f['stack']<=255,'stack_budget',errs)
 # Actual visible synchronization deadlines: every visible WSYNC must complete at the next physical row.
 # This does not claim proof of every possible kernel path or graphics pixel deadline.
 if i>3 and r:
  for reg,val,cy,h in v:
   if reg==2 and cy in r:
    check(h%3==0 and 0<=h<228 and r[cy]==cy+((228-h)%228)//3,'WSYNC_resume_boundary',errs)
 # Explicit guards remain failures.
 if f['guard']:errs.append('bus_or_scratch_guard')
 return list(dict.fromkeys(errs))

# Function accepts only matched adjacent redundant VBLANK/WSYNC strobe pairs immediately before VSYNC.
# Full trace exact outside pairs; all dynamic evidence must exist. Main's specific waiver is NOT a generic whitelist.
def compare(a,b,receipt_ok=True,legacy=False,same=False):
 diffs=[];functional=[];accepted=[];reasons=[]
 for k in ('lines','period','sample_delta','frame_cycle','sample_index','pixels','mask','pcm','audio','visible','latches','all_latches'):
  if a.get(k)!=b.get(k):diffs.append(k)
 if a['ram'][:117]!=b['ram'][:117]:diffs.append('RAM117')
 if not receipt_ok:diffs.append('received_input')
 if [(x[1],x[2]) for x in a['reads']]!=[(x[1],x[2]) for x in b['reads']]:diffs.append('TIA_read_values')
 if [(x[1],x[2]) for x in a['riot']]!=[(x[1],x[2]) for x in b['riot']]:diffs.append('RIOT_read_values')
 if same and (a['bank']!=b['bank'] or a['poll']!=b['poll'] or a['stack']!=b['stack'] or a['resume']!=b['resume'] or a['reads']!=b['reads'] or a['riot']!=b['riot']):diffs.append('same_ROM_native_observer')
 x,y=a['tia'],b['tia'];strict=x==y
 if legacy or a.get('all_latches') is None or b.get('all_latches') is None:reasons.append('missing_full_native_latch_observation')
 if not strict:
  if len(x)!=len(y) or any(t[:2]!=u[:2] for t,u in zip(x,y)):reasons.append('write_count_order_or_value')
  else:
   changed=[i for i,(t,u) in enumerate(zip(x,y)) if t!=u]
   while changed:
    j=changed.pop(0)
    if not changed or changed[0]!=j+1 or j+2>=len(x) or x[j][:2]!=(1,2) or x[j+1][0]!=2 or x[j+2][:2]!=(0,2):reasons.append('not_adjacent_blank_sync_pair');break
    changed.pop(0)
    va,wa,sa=x[j:j+3];vb,wb,sb=y[j:j+3]
    def row(t):return t[2]*3-t[3]
    for t,u in [(va,vb),(wa,wb)]:
     if row(t)!=row(u):reasons.append('physical_row_changed')
    if sa!=sb:reasons.append('VSYNC_changed')
    if a['pre'].get(va[2],(None,))[0]!=2 or b['pre'].get(vb[2],(None,))[0]!=2:reasons.append('VBLANK_not_redundant_full_value')
    ra=a['resume'].get(wa[2]);rb=b['resume'].get(wb[2]);boundary=(row(wa)+228)//3
    if ra is None or rb is None or ra!=rb or ra!=boundary:reasons.append('actual_CPU_resume_missing_or_changed')
    elif not ra<sa[2]:reasons.append('following_deadline')
    lo=min(va[2],vb[2]);hi=boundary
    for e in (a,b):
     if any(lo<=r[0]<=hi for r in e['reads'] if 8<=r[1]<=13) or any(lo<=r[0]<=hi for r in e['riot']):reasons.append('input_read_in_shift_window')
    accepted.append({'old_vblank':va,'new_vblank':vb,'old_wsync':wa,'new_wsync':wb,'resume':[ra,rb],'next_vsync':sa})
 if diffs:reasons.extend(diffs)
 if same and not strict:reasons.append('same_ROM_strict_TIA')
 return {'strict':strict,'functional':not reasons,'failures':list(dict.fromkeys(reasons)),'data_diffs':diffs,'pairs':accepted}

def negative_controls():
 # Synthetic focused comparator unit tests. Do not count as native emulator executions.
 a=frame_events();a.update(id=11,lines=262,period=19912,sample_delta=524,frame_cycle=201279,sample_index=5297,pixels='px',mask='m',pcm='pcm',latches=(0,0,0),all_latches=(0,)*8,ram=bytes(128),stack=250)
 a['tia']=[(1,2,201038,204),(2,2,201041,213),(0,2,201049,9)];a['pre']={201038:(2,2,200000)};a['resume']={201041:201046};b=copy.deepcopy(a);b['tia']=[(1,2,201035,195),(2,2,201038,204),(0,2,201049,9)];b['pre']={201035:(2,2,200000)};b['resume']={201038:201046}
 assert compare(a,b)['functional'] and not compare(a,b)['strict']
 cases={}
 def mutate(label,fn,receipt=True):
  q=copy.deepcopy(b);fn(q);r=compare(a,q,receipt);assert not r['functional'],(label,r);cases[label]=r['failures']
 mutate('full_register_not_redundant',lambda q:q['pre'].update({201035:(0,2,200000)}))
 mutate('paddle_dump_bit',lambda q:q['tia'].__setitem__(0,(1,130,201035,195)))
 mutate('trigger_latch_bit',lambda q:q['tia'].__setitem__(0,(1,66,201035,195)))
 mutate('physical_line_changed',lambda q:q['tia'].__setitem__(1,(2,2,201114,204)))
 mutate('resume_changed',lambda q:q['resume'].update({201038:201047}))
 mutate('resume_missing',lambda q:q['resume'].clear())
 mutate('vsync_deadline_changed',lambda q:q['tia'].__setitem__(2,(0,2,201050,12)))
 mutate('other_TIA_write',lambda q:q['tia'].append((6,12,201055,27)))
 mutate('input_window_read',lambda q:q['riot'].append((201040,640,255)))
 mutate('paddle_trigger_result',lambda q:q['reads'].append((201040,12,128)))
 mutate('receipt_changed',lambda q:None,False)
 for k,val in [('pixels','bad'),('mask','bad'),('pcm','bad'),('audio',[('AUDV0','1','201040')]),('all_latches',(1,0,0,0,0,0,0,0)),('latches',(1,0,0)),('period',19913),('lines',263),('RAM117',None),('visible',[b'bad'])]:
  mutate(k,lambda q,k=k,val=val:q.update({('ram' if k=='RAM117' else k):bytes([1])+bytes(127) if k=='RAM117' else val}))
 mutate('missing_latches',lambda q:q.update(all_latches=None))
 return cases

def run(root,n,lane,legacy=False):
 a,c,b=[root/q for q in ('original','repeat','candidate')]; receipt=(a/'input.bin').read_bytes()
 for d,h in ((a,H['base']),(c,H['base']),(b,H['h5'])):assert sha((d/'loaded.bin').read_bytes())==h
 receipt_ok=(c/'receipt.bin').read_bytes()==receipt==(b/'receipt.bin').read_bytes();assert receipt_ok
 resets=sorted(p.name for p in a.glob('reset-*.bin'));assert resets and resets==sorted(p.name for p in b.glob('reset-*.bin'))==sorted(p.name for p in c.glob('reset-*.bin'))
 reset_ok=all((a/p).read_bytes()==(b/p).read_bytes()==(c/p).read_bytes() for p in resets)
 stats={q:collections.Counter() for q in ('original','repeat','candidate')};routine=collections.Counter();strict_bad=[];func_bad=[];same_bad=[];pairs=[];guard=collections.Counter();data_bad=collections.Counter();previous=None;runlen=0;maxrun=0;lastspawn=None;last_min=None;min_gap=None;gaps=[];witnesses=[];newframes=0
 for af,cf,bf in zip(captured(a,n,legacy),captured(c,n,legacy),captured(b,n,legacy),strict=True):
  i=bf['id'];newframes+=1;assert af['id']==cf['id']==i
  for tag,f in zip(stats,(af,cf,bf)):
   q=stats[tag];q['frames']+=1;q['stack_max']=max(q['stack_max'],255-f['stack']);q['pcm_samples']=f['sample_index'];q[f'lines_{f["lines"]}']+=1
   if len(f['poll'])==2:
    q['vb_max']=max(q['vb_max'],f['poll'][0][1]);q['os_max']=max(q['os_max'],f['poll'][1][1]);q['os_target_exceed']+=int(f['poll'][1][1]>2050)
   for e in timing(f):guard[f'{tag}:{e}']+=1
   q['bank_transitions']+=len(f['bank']);q['actual_wsync_resume_events']+=len(f['resume'])
  s=compare(af,cf,receipt_ok,legacy,same=True);v=compare(af,bf,receipt_ok,legacy)
  if not s['strict'] or s['data_diffs'] or (not legacy and not s['functional']):same_bad.append([i,s['failures']])
  if not v['strict']:strict_bad.append(i)
  if not v['functional']:func_bad.append([i,v['failures']])
  data_bad.update(v['data_diffs'])
  if v['pairs'] and len(pairs)<100:pairs.append([i,v['pairs'],v['failures']])
  r=bf['ram'];q=stats['candidate'];active=bool(r[64] and not r[65]);dual=bool(active and r[69] and r[70]);q['active']+=active;q['dual']+=dual
  runlen=runlen+1 if dual else 0;maxrun=max(maxrun,runlen);q['max_minute']=max(q['max_minute'],r[66]);q['after_min14']+=int(active and r[66]>14)
  full=r[2]==r[4]-r[0] and r[3]==r[5]-r[1] # replaced by catalog lengths below if provided; do not use this heuristic
  lengths=[50,40,39,28,43,49,48,47,43,42,37,24,42,49,47,44]
  full= r[0]//16<len(lengths) and r[1]//16<len(lengths) and r[2]==lengths[r[0]//16] and r[3]==lengths[r[1]//16]
  q['both_full']+=int(active and full);q['full_dual']+=int(dual and full);q['late_dual']+=int(dual and r[66]>14)
  for cy,bank,pc in bf['calls']:routine[NAMES.get((bank,pc),f'{bank}:{pc:04x}')]+=1
  if previous is not None:
   old=previous;oldactive=old[64] and not old[65];q['dual_minute_transitions']+=int(dual and old[66]!=r[66] and oldactive);q['minute_transitions']+=int(active and oldactive and old[66]!=r[66])
   q['deaths']+=int(r[65]>0 and old[65]==0)
   if not active or not oldactive:lastspawn=None
   if active and oldactive:
    for k in range(2):
     if r[69+k] and not old[69+k]:
      q['arrivals']+=1
      if lastspawn is not None:gaps.append(i-lastspawn)
      lastspawn=i
     q['kills']+=int(bool(old[69+k] and not r[69+k]));q['hp_decrease']+=int(r[69+k]<old[69+k]);q['stun_increase']+=int(r[83+k]>old[83+k]);q['knock_increase']+=int(r[87+k]>old[87+k]);q['closures']+=int(old[77+k]>0 and r[77+k]==0)
  previous=r
  if (dual or bf['calls']) and len(witnesses)<30:witnesses.append([i,dual,r[:117].hex(),bf['calls']])
  if bf['fixture'] or bf['readback']:q['diagnostic_fixture_records']+=len(bf['fixture']);q['exact_readback_records']+=len(bf['readback'])
 assert newframes==n
 q=stats['candidate'];q['longest_dual']=maxrun;q['min_arrival_gap']=min(gaps) if gaps else None
 return dict(lane=lane,frames_per_arm=n,paired_frames=n,actual_execution_frames=3*n,legacy=legacy,receipt_sha256=sha(receipt),receipt_ok=receipt_ok,reset_ok=reset_ok,strict_tia='FAIL' if strict_bad else 'PASS',functional_tia='BLOCKED_LEGACY' if legacy else ('FAIL' if func_bad or same_bad or not reset_ok else 'PASS'),strict_diff_count=len(strict_bad),strict_first=strict_bad[:100],functional_failure_count=len(func_bad),functional_first=func_bad[:100],same_rom_failure_count=len(same_bad),same_rom_first=same_bad[:20],other_data_differences=dict(data_bad),timing_and_guard_failures=dict(guard),stats={k:dict(v) for k,v in stats.items()},actual_routine_entries=dict(routine),first_shift_pairs=pairs,witnesses=witnesses,negative_controls=negative_controls())

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path,nargs='?');p.add_argument('n',type=int,nargs='?');p.add_argument('lane',nargs='?');p.add_argument('--legacy',action='store_true');p.add_argument('--out',type=Path);p.add_argument('--selftest',action='store_true');a=p.parse_args()
 if a.selftest:r={'negative_controls':negative_controls(),'status':'UNIT_PASS_ONLY'}
 else:r=run(a.root,a.n,a.lane,a.legacy)
 if a.out:a.out.write_text(json.dumps(r,indent=2))
 print(json.dumps({k:v for k,v in r.items() if k not in ('witnesses','first_shift_pairs','functional_first','same_rom_first')},indent=2))
