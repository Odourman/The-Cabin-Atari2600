"""T2C: host work-volume probe only, not 6502, no gameplay or ROM writes.
Reference: local user project T2_HOST_RESULTS.json, source t2_host_probe.py.
"""
from __future__ import annotations
import json, hashlib, math
from pathlib import Path
from t2_host_probe import Grid, direction_bytes, runs_bytes, union_bitmap, ownership_bitmap, direction_decode, runs_decode

ROOT = Path(__file__).resolve().parent
source = (ROOT/'T2_HOST_RESULTS.json').read_bytes()
records=json.loads(source)

# The host G1-accepted trajectories were already generated with the serial-current-state guard.
result = {
  'scope':'HOST operational workload only, not 6502 cycles or frame execution',
  'source_sha256':hashlib.sha256(source).hexdigest(),
  'grids':[],
}
for record in records['grids']:
    g=Grid(record['grid'])
    paths=record['long_path_G1_host_stress']['path_positions']
    paths=[[tuple(p) for p in path] for path in paths]
    g.valid(paths)
    assert len(set(paths[0])&set(paths[1]))==0
    assert sum(map(len,paths))==sum(record['long_path_G1_host_stress']['path_cells'])
    # verify source payload round-trip for both codecs
    for i,p in enumerate(paths):
        assert direction_decode(direction_bytes(p),len(p),g.roots[i])==p
        assert runs_decode(runs_bytes(p),len(p),g.roots[i])==p
    old_union=union_bitmap(paths,g)
    old_owner=ownership_bitmap(paths,g)
    cases=[]
    for vine,p in enumerate(paths):
        for hit_index in range(len(p)):
            q=[s.copy() for s in paths]
            hit=p[hit_index]
            q[vine]=p[:hit_index]
            new_union=union_bitmap(q,g)
            new_owner=ownership_bitmap(q,g)
            changes=bytes(a^b for a,b in zip(old_union,new_union))
            changed_owner=bytes(a^b for a,b in zip(old_owner,new_owner))
            assert sum(byte.bit_count() for byte in changes)==len(p)-hit_index
            assert q[1-vine]==paths[1-vine]
            assert all(cell not in q[vine] for cell in p[hit_index:])
            assert len(new_union)==len(old_union)
            cases.append({
                'vine':vine,
                'hit_index':hit_index,
                'cell':hit,
                'cells_removed':len(p)-hit_index,
                'changed_union_bytes':sum(b!=0 for b in changes),
                'changed_owner_bytes':sum(b!=0 for b in changed_owner),
                'sequential_root_to_hit_candidates':hit_index+1,
                'full_root_to_tip_checks_if_cut_not_found':len(paths[0])+len(paths[1]),
                'direction_payload_after_cut_bytes':sum(len(direction_bytes(x)) for x in q),
                'rle_payload_after_cut_bytes':sum(len(runs_bytes(x)) for x in q),
                'logical_tip_after_cut':q[vine][-1] if q[vine] else None,
            })
    assert len(cases)==sum(map(len,paths))
    v0=paths[0];v1=paths[1]
    result['grids'].append({
        'name':record['grid'],
        'test_seed':record['long_path_G1_host_stress']['seed'],
        'source_status':'longest observed in 100 G1-accepted host trajectories (NOT maximum)',
        'per_vine_cells':[len(v0),len(v1)],
        'joint_cells':len(v0)+len(v1),
        'per_vine_directions_payload_bytes':[len(direction_bytes(x)) for x in paths],
        'per_vine_rle_payload_bytes':[len(runs_bytes(x)) for x in paths],
        'full_union_bitmap_bytes':len(old_union),
        'full_owner_bitmap_bytes':len(old_owner),
        'cuts_tested_every_cell':len(cases),
        'max_cells_removed_in_cut':max(c['cells_removed'] for c in cases),
        'max_union_bytes_dirtied':max(c['changed_union_bytes'] for c in cases),
        'max_owner_bytes_dirtied':max(c['changed_owner_bytes'] for c in cases),
        'max_root_to_hit_steps_in_single_vine':max(c['sequential_root_to_hit_candidates'] for c in cases),
        'total_naive_path_scan_if_owner_unknown':len(v0)+len(v1),
        'root_cut_details':[c for c in cases if c['hit_index']==0],
        'last_cell_cut_details':[c for c in cases if c['hit_index']==(len(paths[c['vine']])-1)],
        'all_cases_SHA256':hashlib.sha256(json.dumps(cases,sort_keys=True).encode()).hexdigest()
    })
(ROOT/'T2_CUT_WORKLOAD_RESULTS.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print(json.dumps(result,indent=2,ensure_ascii=False))
