from pathlib import Path
import json,collections
D=Path(__file__).parent
old=json.loads((D/'geometry_audit.json').read_text());new=json.loads((D/'runs/geom_a4_s2/geom_audit.json').read_text());a=old+[new];pairs={(q['aim'],q['phase']) for q in a};assert len(pairs)==13 and all(q['readbacks']==8633 and not q['errors'] for q in a)
coords={(x,y,aim) for q in a if q['phase']==1 for x,y,aim,s in q['empty']};assert len(coords)==105
r={'completed_shards':sorted(pairs),'missing_shards':[(aim,s) for s in range(1,7) for aim in range(8) if (aim,s) not in pairs],'checked_geometry_states':sum(q['readbacks'] for q in a),'full_grid':414384,'empty_instances':sum(len(q['empty']) for q in a),'phase1_unique_empty_coords':sorted(coords),'full_phase1':all((i,1) in pairs for i in range(8)),'max_vb':max(q['maxvb'] for q in a),'max_os':max(q['maxos'] for q in a),'max_stack':max(q['max_stack'] for q in a),'source':'12 checkpoint summaries, 1 fresh full raw shard; no claim that 35 missing full shards ran or passed.'}
(D/'geometry_coverage.json').write_text(json.dumps(r,indent=2));print({k:v for k,v in r.items() if k!='phase1_unique_empty_coords'})
