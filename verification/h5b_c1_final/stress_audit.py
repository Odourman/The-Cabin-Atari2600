"""Count only completed, hash-identified native C1 intervals; retain raw failures."""
import sys,importlib.util,collections,json,hashlib,gzip
from pathlib import Path
spec=importlib.util.spec_from_file_location('reference_comparator','verification/cal8b_h5b/closure/functional_compare.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
catalog=json.loads((Path(__file__).parent/'catalog.json').read_text());lengths=[len(p) for p in catalog['paths']]
e=Path(sys.argv[1]);n=int(sys.argv[2]);d=e/'c1';assert hashlib.sha256((d/'loaded.bin').read_bytes()).hexdigest()=='fd09e1de7392fdd85a28d97d989ed5b9299b436a5704935ea3435d491b6b3b32'
q=collections.Counter();errors=[];guard=[];last=None;witnesses={}
journal=gzip.open(e/'frame-audit.jsonl.gz','wt')
for f in m.captured(d,n):
 row={k:f[k] for k in ('id','lines','frame_cycle','sample_index','period','sample_delta','pixels','mask','pcm','poll','stack','all_latches','latches','guard','audio','bank','calls')}
 row['ram117']=f['ram'][:117].hex()
 for k in ('tia','resume','reads','riot'):row[k+'_sha256']=hashlib.sha256(json.dumps(f[k],sort_keys=True,separators=(',',':')).encode()).hexdigest()
 journal.write(json.dumps(row,separators=(',',':'))+'\n')
 q['actual_frames']+=1;q['stack_max']=max(q['stack_max'],255-f['stack']);q['pcm_samples']=f['sample_index'];r=f['ram'];q['max_minute']=max(q['max_minute'],r[66])
 if len(f['poll'])==2:q['VB_max']=max(q['VB_max'],f['poll'][0][1]);q['OS_max']=max(q['OS_max'],f['poll'][1][1]);
 if len(f['poll'])==2 and f['poll'][0][1]==q['VB_max']:witnesses['last_VB_max']=f['id']
 if len(f['poll'])==2 and f['poll'][1][1]==q['OS_max']:witnesses['last_OS_max']=f['id']
 for err in m.timing(f):
  q['timing_errors']+=1
  if len(errors)<100:errors.append([f['id'],err])
 if f['guard']:
  q['guard_events']+=len(f['guard'])
  if len(guard)<100:guard.append([f['id'],f['guard']])
 full=all(r[k]//16<len(lengths) and r[2+k]==lengths[r[k]//16] for k in (0,1));q['both_full_vines']+=int(full);q['full_vines_dual']+=int(full and r[69]>0 and r[70]>0 and r[64] and not r[65]);q['late_full_vines_dual']+=int(full and r[69]>0 and r[70]>0 and r[66]>14 and r[64] and not r[65]);
 for cy,bank,pc in f['calls']:q['PC_%d_%04x'%(bank,pc)]+=1
 active=bool(r[64] and not r[65]);dual=bool(active and r[69] and r[70]);q['dual_frames']+=dual;q['late_active_frames']+=int(active and r[66]>14);q['late_dual_frames']+=int(dual and r[66]>14);q['late_1hp_frames']+=int(active and r[66]>=8 and (r[69]==1 or r[70]==1));q['stable_262_frames']+=int(f['id']>1 and f['lines']==262 and f['period']==19912)
 if active and r[66]>14:witnesses.setdefault('first_after_min14',f['id'])
 if active and r[66]>14 and dual:witnesses.setdefault('first_late_dual',f['id'])
 if active and r[66]>14 and full and dual:witnesses.setdefault('first_late_full_vines_dual',f['id'])
 if last and active and r[66]>14 and any(last[k]==0 and r[k]==1 for k in (69,70)):witnesses.setdefault('first_late_1hp_arrival',f['id'])
 if last:
  q['minute_transitions']+=int(r[66]!=last[66]);q['dual_minute_transitions']+=int(dual and r[66]!=last[66]);q['natural_arrivals']+=sum(int(last[k]==0 and r[k]>0) for k in (69,70));q['natural_1hp_arrivals_min8plus']+=sum(int(last[k]==0 and r[k]==1 and r[66]>=8 and active) for k in (69,70));q['natural_1hp_arrivals_after_min14']+=sum(int(last[k]==0 and r[k]==1 and r[66]>14 and active) for k in (69,70))
 last=r
journal.close()
assert q['actual_frames']==n
out={'rom_sha256':'fd09e1de7392fdd85a28d97d989ed5b9299b436a5704935ea3435d491b6b3b32','counts':q,'witnesses':witnesses,'timing_error_samples':errors,'guard_samples':guard,'scope':'Natural native external controller policy. No synthetic fixture or RAM injection. Observed maxima, not universal WCET.'};(e/'stress-audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
