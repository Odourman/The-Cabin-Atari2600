"""Exhaustive finite geometric obligations for the separate inductive proof."""
from t1b_model import *
records=[];chains=[];excluded=[];collision_cases=0
for name in ('hybrid4x8','uniform4x4'):
 g=Grid(name)
 # Independently check every single-cell forbidden set against raw AABB overlap.
 for p,B in g.rects.items():
  direct={a for a in C if overlap(body(a),B)};assert direct==set(forbidden(B));collision_cases+=1
 for v in (0,1):
  chain=entry_chain(g,v);chains.append({'grid':name,'vine':v,'entry_to_first_normal':chain})
  inward=2 if v==0 else 3;allowed={p for p in g.rects if g.allowed(p,v,H,V)};entry=set(chain[:-1])
  records.append(local_certificate(g,v,None,g.roots[v],inward))
  for child in sorted(allowed):
   for d,(dx,dy) in enumerate(D):
    parent=child[0]-dx,child[1]-dy
    if parent not in allowed:continue
    if child in entry and d!=inward:
     excluded.append({'grid':name,'vine':v,'parent':parent,'child':child,'direction':d,'reason':'Outward entry-corridor step revisits a cell already in the rooted simple-path prefix; cannot be accepted by guard.'});continue
    records.append(local_certificate(g,v,parent,child,d))
summary={'all_local_obligations_satisfied':True,'single_cell_collision_formulas_checked':collision_cases,'certified_root_insertions':sum(r['parent'] is None for r in records),'certified_tip_extensions':sum(r['parent'] is not None for r in records),'excluded_unreachable_outward_entry_edges':len(excluded),'per_grid':{name:{'roots':sum(r['grid']==name and r['parent'] is None for r in records),'extensions':sum(r['grid']==name and r['parent'] is not None for r in records)} for name in ('hybrid4x8','uniform4x4')},'not_a_global_state_enumeration':True,'scope':'Finite local set inclusions + entry-chain structure. The all-history claim additionally uses the explicit mathematical induction in PROOF.md.'}
(OUT/'local_certificates.json').write_text(json.dumps({'summary':summary,'entry_chains':chains,'excluded_edges':excluded,'certificates':records},indent=2)+'\n');print(json.dumps(summary,indent=2))
