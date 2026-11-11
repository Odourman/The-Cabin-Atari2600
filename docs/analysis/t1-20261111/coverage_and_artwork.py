"""Constructive per-target witnesses, not exhaustive growth/RNG reachability."""
from analyze_geometry import Grid,D,ROOT,OUT
from PIL import Image
import json

def coverage(v,other_present):
 g=Grid('hybrid4x8');normal=[(c,r) for c,r in g.rects if g.rects[c,r][0]>=40 and g.rects[c,r][2]<=120 and g.rects[c,r][1]>=62 and g.rects[c,r][3]<=130]
 found={};unfound=[]
 for target in normal:
  c,r=target;root=g.roots[v]
  for turn in range(2,11):
   paths=[[],[]];paths[v]=[root]
   if other_present:paths[1-v]=[g.roots[1-v]]
   seq=[]
   dr=turn-root[1]
   seq +=[(2 if dr>0 else 3,abs(dr))]
   dc=c-root[0]
   if dc:seq.append((0 if dc>0 else 1,abs(dc)))
   dr2=r-turn
   if dr2:seq.append((2 if dr2>0 else 3,abs(dr2)))
   last=2 if v==0 else 3;run=1;ok=True
   for direction,n in seq:
    for _ in range(n):
     if direction!=last and (run<2 or (direction//2==last//2)):ok=False;break
     p=(paths[v][-1][0]+D[direction][0],paths[v][-1][1]+D[direction][1])
     if not g.candidate_ok(paths,v,p,direction,12,16):ok=False;break
     paths[v].append(p);run=run+1 if direction==last else 1;last=direction
    if not ok:break
   if ok and paths[v][-1]==target:found[str(target)]=paths[v];break
  if str(target) not in found:unfound.append(target)
 return {'vine':v,'other_root_present':other_present,'normal_target_cells':len(normal),'constructively_reached':len(found),'no_witness_found':unfound,'paths':found,'not_an_unreachability_proof_for_unfound':True}

if __name__=='__main__':
 cov=[coverage(v,present) for present in (False,True) for v in (0,1)]
 (OUT/'constructive_coverage.json').write_text(json.dumps(cov,indent=2)+'\n')
 maps={}
 for state in ('D00_CC','D01_OC','D02_CO','D03_OO'):
  im=Image.open(ROOT/f'inputs/original/assets/doors/{state}.png').convert('RGB');rows=[]
  for y in range(192):
   runs=[]
   for x in range(160):
    rgb=im.getpixel((x,y));color='#%02x%02x%02x'%rgb
    if not runs or runs[-1]['rgb']!=color:runs.append({'x0':x,'x1':x+1,'rgb':color})
    else:runs[-1]['x1']=x+1
   rows.append({'y':y,'runs':runs})
  maps[state]=rows
 (OUT/'artwork_pixel_runs.json').write_text(json.dumps(maps,indent=2)+'\n')
 im=Image.open(ROOT/'inputs/original/assets/doors/D00_CC.png').convert('RGB');walls={}
 for name,(l,t,r,b) in {'top':(0,0,160,46),'bottom':(0,146,160,192),'left':(0,46,28,146),'right':(132,46,160,146)}.items():
  pts=[(x,y) for y in range(t,b) for x in range(l,r) if im.getpixel((x,y)) in ((134,61,11),(153,87,24))]
  walls[name]=[min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts)+1,max(y for x,y in pts)+1]
 (OUT/'wall_envelopes.json').write_text(json.dumps({'half_open_envelopes_not_filled_collision_masks':walls},indent=2)+'\n')

 print(json.dumps([{k:v for k,v in item.items() if k!='paths'} for item in cov],indent=2))
