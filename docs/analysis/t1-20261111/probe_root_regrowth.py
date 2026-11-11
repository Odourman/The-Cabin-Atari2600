"""T1 counterexample to direct root-bypass reuse, not a full-game reachable trace."""
from analyze_geometry import Grid,extend_fixture,components,direct_components,svg,ROOT
import json

g=Grid('hybrid4x8');prefix=extend_fixture(g,12,16,[(0,2,9)]);paths=[[tuple(p) for p in path] for path in prefix['paths']];stages=[]
def record(name):
 free=g.rows(paths);topology,_=components(free);rects=[g.rects[p] for path in paths for p in path];assert sorted(topology['component_sizes'])==direct_components(rects)
 stages.append({'stage':name,'paths':[p[:] for p in paths],'topology':topology});return free
before=record('both_roots_upper_to_row9')
paths[1]=[];after=record('lower_root_cut')
assert all((a&b)==a for a,b in zip(before,after))
p=(13,10);assert g.candidate_ok(paths,0,p,2,12,16);paths[0].append(p);record('upper_advances_one_cell_during_absence')
ordinary=g.candidate_ok(paths,1,g.roots[1],3,12,16);assert ordinary is False
# Mirrors the old empty-tip TryGrow -> GrowPlace branch: no TestCell/Clearance here.
paths[1]=[g.roots[1]];record('lower_root_returns_with_old_bypass')
assert stages[0]['topology']['component_sizes'] and len(stages[0]['topology']['component_sizes'])==1
assert sorted(stages[-1]['topology']['component_sizes'])==[3649,4005]
r={'scope':'Future shared-grid host fixture using the OLD root-bypass semantics. Assumes the lower bitmap root can be cut/absent and regrown, as existing code permits. Not a reset/LFSR/cooldown-timing reachability proof; not a canon-permitted clearance exemption.','grid':'hybrid4x8','h_margin_px':12,'v_margin_px':16,'old_source_branch':'TryGrow empty-tip branch (before GrowFromTip) jumps directly to GrowPlace, bypassing TestCell/Clearance','root_wall_exception_must_not_exempt_other_vine_clearance':True,'ordinary_root_clearance_would_accept':ordinary,'gap_after_regrowth_px':138-130,'actor_height_px':12,'stages':stages}
(ROOT/'results/root_regrowth_probe.json').write_text(json.dumps(r,indent=2)+'\n');svg('root_regrowth_failure.svg',g,paths,'T1 shared-grid hazard: old root bypass closes an 8px gap')
print(json.dumps({'ordinary_root_clearance_accepts':ordinary,'final_component_sizes':stages[-1]['topology']['component_sizes'],'gap_px':8,'stages':[{'stage':s['stage'],'component_sizes':s['topology']['component_sizes']} for s in stages]},indent=2))
