#!/usr/bin/env python3
"""Audit actual injection lineage, branch replay coverage, and overlapping counts."""
import audit_domain as d
from pathlib import Path
import collections,json
P=Path(__file__).resolve().parent
old=d.rows(d.I/'core/runs/TI_frozen_original_normal/tia.log.gz');inj=[q for q in old if q['fixture']];assert len(inj)==1 and inj[0]['frame']==11
q=inj[0];prev=old[9]['post'];delta=[dict(address=f'{i+128:02X}',before=a,after=b) for i,(a,b) in enumerate(zip(prev,q['pre'])) if a!=b];assert delta==[dict(address='95',before=163,after=151)]
fresh=d.rows(P/'native_runner/runs/original_no_fixture/tia.log.gz');assert not any(x['fixture'] for x in fresh)
legacy=dict(frame=11,changes=delta,old_loaded_rom_sha=d.sha((d.I/'core/runs/TI_frozen_original_normal/loaded.bin').read_bytes()),historical_frame1240=dict(polls=old[1239]['poll'],lines=old[1239]['lines'],raw=old[1239]['pre'].hex()),no_fixture_frame1240=dict(polls=fresh[1239]['poll'],lines=fresh[1239]['lines'],raw=fresh[1239]['pre'].hex()),classification='RNG_SEEDED_TRAJECTORY_NOT_COLD_START_REACHABILITY_PROOF')
natural={}
for mode in ('normal','expert'):
 rows=d.rows(d.A/'native'/f'natural_{mode}_TI'/'tia.log');x=d.rows(P/'native_runner/runs'/f'{mode}_natural_branch'/'tia.log.gz');q=x[2];r=rows[2];natural[mode]=dict(recorded_frames=len(rows),max_survival_seconds=max(d.get(y['post'],'MinBin')*60+d.get(y['post'],'SecBin') for y in rows),dual_live_frame_ends=sum(d.get(y['post'],'HP')>0 and d.get(y['post'],'HP',1)>0 for y in rows),startup_frame3_ram_deltas=[dict(address=f'{i+128:02X}',new=a,old=b) for i,(a,b) in enumerate(zip(q['post'],r['post'])) if a!=b])
for m in ('normal','expert'):
 p=P/'native_runner/runs'/f'{m}_local_successor';r=d.rows(p/'tia.log.gz');assert [q['frame'] for q in r if q['fixture']]==[11]
 # An exact valid successor of an injected ancestor is not a proven naturally reachable state.
legacy['prior_reference_note']='Archived original Manual A timing 2621 was an RNG-seeded witness, not a pure cold-start trajectory; subsequent input is normal.'
diag=d.readj(d.O/'classifications2352.json');b=[x for x in diag if x['metrics']['vblank']<=2600<x['q_vblank']];assert len(b)==15 and all(x['classification'].startswith('EXCLUDED') for x in b)
new={'original_witness':legacy,'natural_lane_detail':natural,'mass_new_q_crossings':dict(collections.Counter(x['classification'] for x in b)),'local_successors_single_injection':True,'note':'No hidden fixture in three new natural lanes; reset seed is documented. Actual reset-to-anchor native replay proves reachability under the observed emulator conditions, not every hardware start.'}
d.save('provenance.json',new);print(json.dumps(new,indent=2))
