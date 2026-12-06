"""Streaming native observations; first intended HP delta is explicitly separated from later gameplay."""
import sys,importlib.util,collections,json,hashlib
from pathlib import Path
spec=importlib.util.spec_from_file_location('reference_comparator','verification/cal8b_h5b/closure/functional_compare.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
catalog=json.loads((Path(__file__).parent/'catalog.json').read_text());lengths=[len(p) for p in catalog['paths']]
E=Path(sys.argv[1]);N=int(sys.argv[2]);lane=sys.argv[3]
negative=m.negative_controls();summaries={};first=None;prefix_errors=[];same_errors=[];timing_errors=[];independent={}
arms=('h5b','h5b-repeat','c1','c1-repeat')
expected=dict(zip(arms,('2f580c04dc607fd5d2760a34bf135ef178fd9d54563bf90c2ce6ceb86b95dd0f',)*2+('fd09e1de7392fdd85a28d97d989ed5b9299b436a5704935ea3435d491b6b3b32',)*2))
for arm in arms:
 assert hashlib.sha256((E/arm/'loaded.bin').read_bytes()).hexdigest()==expected[arm]
 independent[arm]=collections.Counter()
receipt_errors=[];reset_errors=[]
for source,repeat in (('h5b','h5b-repeat'),('c1','c1-repeat')):
 if (E/source/'input.bin').read_bytes()!=(E/repeat/'receipt.bin').read_bytes():receipt_errors.append(source)
 resets=sorted(x.name for x in (E/source).glob('reset-*.bin'))
 if not resets or any(not (E/repeat/x).exists() or (E/source/x).read_bytes()!=(E/repeat/x).read_bytes() for x in resets):reset_errors.append(source)
for frames in zip(*(m.captured(E/a,N) for a in arms),strict=True):
 a,ar,b,br=frames;i=b['id'];assert all(f['id']==i for f in frames)
 for arm,f in zip(arms,frames):
  q=independent[arm];q['frames']+=1;q['stack_max']=max(q['stack_max'],255-f['stack']);q['pcm_samples']=f['sample_index'];q['max_minute']=max(q['max_minute'],f['ram'][66]);q['guard_events']+=len(f['guard'])
  if len(f['poll'])==2:q['VB_max']=max(q['VB_max'],f['poll'][0][1]);q['OS_max']=max(q['OS_max'],f['poll'][1][1])
  for err in m.timing(f):
   if len(timing_errors)<100:timing_errors.append([arm,i,err])
   q['timing_errors']+=1
  r=f['ram'];full=all(r[k]//16<len(lengths) and r[2+k]==lengths[r[k]//16] for k in (0,1));q['both_full_vines']+=int(full);q['full_vines_dual']+=int(full and r[69]>0 and r[70]>0 and r[64] and not r[65]);q['late_full_vines_dual']+=int(full and r[69]>0 and r[70]>0 and r[66]>14 and r[64] and not r[65]);
  for cy,bank,pc in f['calls']:q['PC_%d_%04x'%(bank,pc)]+=1
  active=bool(r[64] and not r[65]);q['late_active_frames']+=int(active and r[66]>14);q['dual_frames']+=int(active and r[69]>0 and r[70]>0)
  q['late_1hp_frames']+=int(active and r[66]>=8 and (r[69]==1 or r[70]==1));q['stable_262_frames']+=int(i>1 and f['lines']==262 and f['period']==19912)
 for tag,x,y in (('h5b',a,ar),('c1',b,br)):
  c=m.compare(x,y,same=True)
  if not c['functional']:
   if len(same_errors)<100:same_errors.append([tag,i,c['failures']])
   independent[tag]['same_ROM_failures']+=1
 # Candidate and baseline independently receive the same controller tape; later reads may diverge legitimately.
 c=m.compare(a,b)
 if first is None and not c['functional']:
  delta=[k+128 for k,(x,y) in enumerate(zip(a['ram'][:117],b['ram'][:117])) if x!=y]
  hp=[k for k in (0xc5,0xc6) if k in delta and a['ram'][k-128]==2 and b['ram'][k-128]==1]
  allowed=set(hp+[0x8e+k-0xc5 for k in hp])
  authorized=bool(hp) and set(delta)<=allowed and not (set(c['data_diffs'])-{'RAM117','visible'}) and a['tia']==b['tia'] and a['reads']==b['reads'] and a['riot']==b['riot']
  first={'frame':i,'RAM_delta':delta,'authorized_HP_delta':authorized,'differences':c['failures'],'baseline_ram':a['ram'].hex(),'candidate_ram':b['ram'].hex()}
  if not authorized:prefix_errors.append(first)
 if first is None:
  for field in ('tia','reads','riot','poll','resume','stack'):
   if a[field]!=b[field]:prefix_errors.append([i,'strict_before_HP_delta',field])
out={'lane':lane,'native_frames_per_arm':N,'candidate_actual_frames':2*N,'negative_controls':negative,'same_ROM_errors':same_errors,'receipt_errors':receipt_errors,'reset_errors':reset_errors,'predivergence_errors':prefix_errors,'first_divergence':first,'timing_error_samples':timing_errors,'arms':independent,'scope':'Natural controller tape; after first HP difference cross-ROM frame equivalence is not asserted. All same-ROM repeats remain exact. Stock observer qualification is separate.'}
(E/'native-audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,default=dict))
