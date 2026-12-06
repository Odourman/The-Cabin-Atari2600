#!/usr/bin/env python3
"""Independent recovery audit of already executed C1 capture evidence. No emulation counts added."""
import collections, gzip, hashlib, json, pathlib, struct, sys, itertools
ROOT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
A=ROOT/'actions'; D=ROOT/'directed'; OUT=ROOT/'delivery'
C1='fd09e1de7392fdd85a28d97d989ed5b9299b436a5704935ea3435d491b6b3b32'
H5='2f580c04dc607fd5d2760a34bf135ef178fd9d54563bf90c2ce6ceb86b95dd0f'
sha=lambda x:hashlib.sha256(x).hexdigest()
read=lambda p:json.loads(p.read_text())
rom=(D/'c1.bin').read_bytes(); base=(D/'h5b.bin').read_bytes()
assert sha(rom)==C1 and sha(base)==H5 and len(rom)==len(base)==16384
changes=[i for i,(a,b) in enumerate(zip(base,rom)) if a!=b];assert len(changes)==112 and all(i//4096==3 for i in changes)
# Independent bus address oracle; exact 6502 wrong-page reads, not a blanket hole exemption.
def bus_class(b,pc,target,addr,value,ordinal,op,cartridge):
 assert ordinal==4 and 0<=b<=3 and 0xf000<=pc<=0xfff3 and 0xf000<=addr<0xfff6
 off=b*4096+(pc&4095); assert cartridge[off]==op and cartridge[b*4096+(addr&4095)]==value
 if op==0xbd:
  assert (b,pc) in [(1,0xf085),(1,0xf0ae)]
  start=cartridge[off+1]+256*cartridge[off+2]
  assert start==0xf5d2 and 46<=target-start<=105
 else:
  assert b==2 and pc in (0xf312,0xf319,0xf31b,0xf326,0xf32d,0xf32f) and op in (0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0)
  start=pc+2; target2=start+int.from_bytes(cartridge[off+1:off+2], 'little',signed=True);assert target2==target
 assert start//256!=target//256 and addr==(start&0xff00)|(target&255)
 return op!=0xbd

def bus_summary(x):
 assert x['observed_bus_cycles']==x['classified']==sum(v['count'] for v in x['classes']) and not x['unexplained']
 branches=0
 for v in x['classes']:
  if bus_class(v['bank'],v['pc'],v['target'],v['dummy'],v['value'],v['instruction_cycle_ordinal'],v['opcode'],rom): branches+=v['count']
 return {'total':x['classified'],'branch_guard':branches,'indexed_dummy':x['classified']-branches,'class_count':len(x['classes'])}

# Parse the raw directed traces again, including exact TIA updates before/at intended HP delta.
fields=('VERIFY_TIA_UPDATED','H5_RESUME','H5_READ','H5_RIOT_INPUT','CABIN_AUDIO','GR_VISIBLE','HEALTH_TIMINT','H5_VBLANK_PRE','QUAL_BANK','H5_CLATCH_ALL','CABIN_CLATCH','SAFE_STACK')
def directed_arm(p,expected):
 cart=(p/'loaded.bin').read_bytes();assert sha(cart)==expected
 out=[]; now=collections.defaultdict(list); rawguards=0; rawbus=collections.Counter(); pending=None
 with gzip.open(p/'tia.log.gz','rt') as f:
  for line in f:
   v=line.strip().split(','); tag=v[0]
   if tag=='C1_BUS_CYCLE':
    n,start,ordinal,bank,pc,addr,value,after=v[1:]; n,start,ordinal,bank,after=map(int,(n,start,ordinal,bank,after));pc,addr,value=map(lambda z:int(z,16),(pc,addr,value));assert bank==after and n-start==ordinal==4
    h=next(f).strip().split(',');assert h[0]=='SAFE_HOLE' and int(h[1])==n and int(h[2],16)==addr and int(h[3],16)==value and int(h[4])==bank and int(h[5],16)==pc
    off=bank*4096+(pc&4095);op=cart[off]
    if op==0xbd: target=cart[off+1]+256*cart[off+2]+int(h[6])
    else: target=pc+2+int.from_bytes(cart[off+1:off+2],'little',signed=True)
    branch=bus_class(bank,pc,target,addr,value,ordinal,op,cart)
    rawbus['branch_guard' if branch else 'indexed_dummy']+=1
    if branch: assert next(f).strip()=='SAFE_FORBIDDEN_READ';rawguards+=1
   elif tag=='SAFE_FORBIDDEN_READ':raise AssertionError(('unpaired raw guard',p))
   elif tag in ('SAFE_SCRATCH_READ_BEFORE_WRITE','SAFE_STACK_OVERFLOW'):raise AssertionError((p,line))
   elif tag=='CABIN_FRAME':
    now['id']=int(v[1]);now['lines']=int(v[2]);now['ram']=bytes.fromhex(v[3])[:117];out.append(now);now=collections.defaultdict(list)
   elif tag in ('H5_CLATCH_ALL','CABIN_CLATCH','SAFE_STACK'):
    assert out[-1]['id']==int(v[1]);out[-1][tag].append(v[1:])
   elif tag in fields:now[tag].append(v[1:])
 assert len(out)==14
 with gzip.open(p/'native-frames.gz','rb') as f,gzip.open(p/'p1-mask.gz','rb') as m,open(p/'native-audio.s16','rb') as a:
  assert struct.unpack('<I',f.read(4))==(51200,); prevcy=prevs=0
  for e in out:
   i,cy,s=struct.unpack('<QQQ',f.read(24));assert i==e['id']==struct.unpack('<Q',m.read(8))[0];raw=f.read(51200);mask=m.read(51200);pcm=a.read(2*(s-prevs));assert len(raw)==len(mask)==51200 and max(mask)<=1 and len(pcm)==2*(s-prevs)
   e.update(pixels=sha(raw),mask=sha(mask),pcm=sha(pcm),period=cy-prevcy,samples=s-prevs)
   if i>1:assert e['lines']==262 and e['period']==19912 and e['samples']==524
   prevcy,prevs=cy,s
  assert not f.read(1) and not m.read(1)
 return out,dict(rawbus),rawguards

case_results={}; bus_count=collections.Counter(); directed_pc=collections.Counter()
for p in sorted(D.iterdir()):
 if not (p/'native-audit.json').exists():continue
 arms={}
 for name,expected in [('h5b',H5),('h5b-repeat',H5),('c1',C1),('c1-repeat',C1)]:
  frames,bus,guards=directed_arm(p/name,expected);arms[name]=frames;bus_count.update(bus)
 for name in ['h5b','c1']:
  assert (p/name/'input.bin').read_bytes()==(p/(name+'-repeat')/'receipt.bin').read_bytes()
  for r in (p/name).glob('reset-*.bin'):assert r.read_bytes()==(p/(name+'-repeat')/r.name).read_bytes()
  assert arms[name]==arms[name+'-repeat'],(p,name,'same ROM divergence')
 first=None
 for x,y in zip(arms['h5b'],arms['c1']):
  i=x['id'];assert i==y['id']; diff=[k for k in set(x)|set(y) if x.get(k)!=y.get(k)]
  if first is None and diff:
   delta=[i+128 for i,(a,b) in enumerate(zip(x['ram'],y['ram'])) if a!=b]
   # QUAL_BANK or GR_VISIBLE are architecture/visible snapshots; first delta must not affect audio/video/TIA/input.
   protected=[k for k in diff if k not in ('ram','GR_VISIBLE','QUAL_BANK')]
   assert not protected and delta in ([142,197],[143,198]),(p,i,diff,delta)
   assert all(x['ram'][k-128]==2 and y['ram'][k-128]==1 for k in delta)
   first={'frame':i,'ram_delta':delta,'differing_fields':sorted(diff)}
  if first is None:assert not diff
 # native report controls full observable comparisons; stricter raw first delta above
 case_results[p.name]={'first_divergence':first,'frames_per_arm':len(arms['c1']),'same_rom_exact':True}
assert len(case_results)==15

# Stress compact captures include per-frame hashes of actual captured video/mask/PCM and complete RAM, not the original multi-GB AV traces.
ids={'evade-12345':16010267162,'evade-54321':16010194481,'expert-12345':16010691800,'expert-54321':16010257567,'normal-12345':16010571923,'normal-54321':16011075985}
cat=read(ROOT/'cp2/tests/catalog.json'); lengths=list(map(len,cat['paths'])); stress={};unique={}; pc_sum=collections.Counter();snapshots=0; video_match={}
for label,id in ids.items():
 p=A/str(id);assert sha((p/'loaded.bin').read_bytes())==C1
 inp=sha((p/'input.bin').read_bytes()); h=hashlib.sha256(); c=collections.Counter(); pc=collections.Counter(); snaps={};prev=None
 sp=p/'snapshots/SNAPSHOT_PROVENANCE.json'
 if sp.exists():snaps={v['frame']:v for v in read(sp)['frames']}
 video_meta=read(p/'C1_NATIVE_EXPERT_LATE_5MIN.json') if (p/'C1_NATIVE_EXPERT_LATE_5MIN.json').exists() else None
 with gzip.open(p/'frame-audit.jsonl.gz','rb') as f:
  for line in f:
   h.update(line);x=json.loads(line);c['frames']+=1;i=x['id'];assert i==c['frames'];r=bytes.fromhex(x['ram117']);assert len(r)==117
   if i>1:assert x['lines']==262 and x['period']==19912 and x['sample_delta']==524;c['stable']+=1
   if i>3:
    assert len(x['poll'])==2 and len(x['all_latches'])==8
    vb,os=x['poll'];assert vb[0]<os[0] and vb[2]==os[2]==64 and not (vb[3]&128 or os[3]&128)
    assert vb[1]<=2600 and os[1]<=2150 and 244<=x['stack']<=255
   if len(x['poll'])==2:c['VB_max']=max(c['VB_max'],x['poll'][0][1]);c['OS_max']=max(c['OS_max'],x['poll'][1][1])
   c['stack_max']=max(c['stack_max'],255-x['stack']);c['max_minute']=max(c['max_minute'],r[66]);c['guard_events']+=len(x['guard']);assert all(g=='SAFE_FORBIDDEN_READ' for g in x['guard'])
   active=bool(r[64] and not r[65]);dual=bool(active and r[69] and r[70]);full=all(r[k]//16<len(lengths) and r[2+k]==lengths[r[k]//16] for k in (0,1));c['dual_frames']+=dual;c['full_vines_dual']+=dual and full;c['late_full_vines_dual']+=dual and full and r[66]>14;c['late_active_frames']+=active and r[66]>14;c['late_dual_frames']+=dual and r[66]>14
   if prev is not None:
    c['dual_minute_transitions']+=dual and r[66]!=prev[66]
    c['late_1hp_arrivals']+=sum(prev[k]==0 and r[k]==1 and active and r[66]>14 for k in (69,70))
   prev=r
   for cy,bk,addr in x['calls']:pc[f'{bk}:{addr:04x}']+=1
   if i in snaps:
    s=snaps[i];stem=p/'snapshots'/f'frame-{i:06d}';assert sha(stem.with_suffix('.indexed.bin').read_bytes())==s['indexed_sha256']==x['pixels'];assert sha(stem.with_suffix('.s16').read_bytes())==s['PCM_sha256']==x['pcm'];snapshots+=1
   if video_meta and i in (video_meta['first'][0],video_meta['last'][0]):
    v=video_meta['first'] if i==video_meta['first'][0] else video_meta['last'];assert [i,x['frame_cycle'],x['sample_index'],x['pixels']]==v;video_match[str(i)]=True
 assert c['frames']==150000 and c['stable']==149999
 b=bus_summary(read(p/'bus-audit.json'));assert b['branch_guard']==c['guard_events'],(label,b,c)
 old=read(p/'stress-audit.json')['counts'];assert all(c[k]==old.get(k,0) for k in ['VB_max','OS_max','stack_max','max_minute','dual_frames','full_vines_dual','late_full_vines_dual','late_active_frames','late_dual_frames','dual_minute_transitions','guard_events'])
 assert c['late_1hp_arrivals']==old.get('natural_1hp_arrivals_after_min14',0)
 digest=h.hexdigest();stress[label]={'artifact':id,'receipt_sha256':inp,'decompressed_frame_audit_sha256':digest,'counts':dict(c),'pc_entries':dict(pc),'bus':b}
 if inp in unique:assert digest==unique[inp]['decompressed_frame_audit_sha256']
 else:unique[inp]=stress[label];pc_sum.update(pc)
assert len(unique)==5

prefix={}
for mode,id in [('expert',16010114869),('normal',16009648829)]:
 p=A/str(id);v=read(p/'native-audit.json');assert not any(v[k] for k in ['same_ROM_errors','receipt_errors','reset_errors','predivergence_errors']);assert v['first_divergence']['differences']==['RAM117'] and v['first_divergence']['authorized_HP_delta']; assert v['native_frames_per_arm']==57003
 for k,digest in [('h5b',H5),('c1',C1)]:
  assert sha((p/k/'loaded.bin').read_bytes())==digest
  assert (p/k/'input.bin').read_bytes()==(p/(k+'-repeat')/'receipt.bin').read_bytes()
  for r in (p/k).glob('reset-*.bin'):assert r.read_bytes()==(p/(k+'-repeat')/r.name).read_bytes()
  assert v['arms'][k]==v['arms'][k+'-repeat']
 for key,n in v['arms']['c1'].items():
  if key.startswith('PC_'): _,bk,addr=key.split('_');pc_sum[f'{bk}:{addr}']+=n
 prefix[mode]={'artifact':id,'first':v['first_divergence'],'candidate_receipt_sha256':sha((p/'c1/input.bin').read_bytes()),'counts':v['arms']['c1'],'negative_controls':len(v['negative_controls'])}
assert len({*unique,*[v['candidate_receipt_sha256'] for v in prefix.values()]})==7
b=read(A/'16012399588/complete-bus-replay.json');assert b['same_ROM_old_v2_vs_new_v3_buffered'] and not b['same_ROM_errors'] and b['reset_snapshots_identical'] and b['input_receipt_identical'];replay_bus=bus_summary(b['bus']);assert replay_bus['branch_guard']==prefix['expert']['counts']['guard_events']==47
rasters=[]
for p in sorted(A.glob('*/evidence/native-raster-audit.json')):
 v=read(p);assert v['frames']==150000 and v['mature_frames_with_visible_WSYNC']==149997 and v['counts']['visible_WSYNC_pairs']==149997*192 and v['counts']['max_visible_CPU_work_to_WSYNC']==76 and v['counts']['unpaired_visible_WSYNC']==0 and not v['error_samples'] and not v['unpaired_samples'];rasters.append({'artifact':p.parent.parent.name,'report':v})
assert len(rasters)==6
summary={'frozen_rom':C1,'changed_ROM_bytes':len(changes),'directed_cases':case_results,'directed_bus':dict(bus_count),'stress':stress,'prefix':prefix,'bus_replay':replay_bus,'raster_reports':rasters,'checked_native_pixel_PCM_snapshots':snapshots,'video_endpoint_match':video_match,'unique_received_sequences':7,'nonduplicate_natural_candidate_intervals':864006,'candidate_primary_aggregate_including_same_ROM':1128012,'extra_candidate_bus_replay':57003,'directed_candidate_intervals':420,'candidate_documented_total':1185435,'baseline_documented_total':228432,'all_documented_native_intervals':1413867,'critical_PC_entries_deduplicated_natural':dict(pc_sum)}
(OUT/'recovery_audit.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k not in ('stress','prefix','raster_reports','directed_cases')},indent=2))
