"""T1 host geometry only. No assembly, ROM writes, game RNG or runtime timing claims."""
from pathlib import Path
from collections import deque,Counter
import json,math,random,re,hashlib,ast
from PIL import Image
ROOT=Path(__file__).resolve().parent;SRC=ROOT/'inputs/original/src';OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
D=((1,0),(-1,0),(0,1),(0,-1));FLOOR=(28,46,132,146);W,H=97,89;ALL=(1<<W)-1

def overlap(a,b):return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
def occupied_rows(rects):
 forbidden=[0]*H
 for l,t,r,b in rects:
  x0=max(28,l-7);x1=min(125,r);y0=max(46,t-11);y1=min(135,b)
  if x0>=x1 or y0>=y1:continue
  bits=((1<<(x1-x0))-1)<<(x0-28)
  for y in range(y0-46,y1-46):forbidden[y]|=bits
 return [ALL^x for x in forbidden]
def components(free):
 left=free[:];sizes=[];labels=[[-1]*W for _ in range(H)]
 while any(left):
  sy=next(y for y,x in enumerate(left) if x);bit=left[sy]&-left[sy];seen=[0]*H;seen[sy]=bit;q=deque([sy]);inqueue={sy}
  while q:
   y=q.popleft();inqueue.remove(y);v=seen[y]
   while True:
    n=v|(((v<<1)|(v>>1))&free[y])
    if n==v:break
    v=n
   seen[y]=v
   for yy in (y-1,y+1):
    if 0<=yy<H:
     n=v&free[yy]&~seen[yy]
     if n:
      seen[yy]|=n
      if yy not in inqueue:q.append(yy);inqueue.add(yy)
  k=len(sizes);sizes.append(sum(x.bit_count() for x in seen))
  for y,bits in enumerate(seen):
   left[y]&=~bits
   while bits:
    b=bits&-bits;labels[y][b.bit_length()-1]=k;bits-=b
 return {'component_sizes':sizes,'free_anchors':sum(sizes),'left_spawn_component':labels[90-46][28-28],'right_spawn_component':labels[90-46][124-28],'center_component':labels[90-46][76-28],'left_close_zone_free_anchors':sum(labels[y-46][x-28]>=0 for x in (28,29) for y in range(76,105)),'right_close_zone_free_anchors':sum(labels[y-46][x-28]>=0 for x in (123,124) for y in range(76,105))},labels

def direct_components(rects):
 # Independent ordinary BFS, with per-anchor half-open AABB overlap checks.
 free={(x,y) for y in range(46,135) for x in range(28,125) if not any(overlap((x,y,x+8,y+12),r) for r in rects)};sizes=[]
 while free:
  seed=min(free);free.remove(seed);q=deque([seed]);n=0
  while q:
   x,y=q.popleft();n+=1
   for dx,dy in D:
    p=x+dx,y+dy
    if p in free:free.remove(p);q.append(p)
  sizes.append(n)
 return sorted(sizes)

class Grid:
 def __init__(self,name):
  self.name=name;self.ncols=26;self.rootcol=13
  if name=='hybrid4x8':self.tops=[46,54,62,70,78,86,94,102,106,114,122,130,138]
  elif name=='uniform4x4':self.tops=list(range(46,146,4))
  else:raise ValueError(name)
  self.ends=self.tops[1:]+[146];self.nrows=len(self.tops)
  self.roots=((13,0),(13,self.nrows-1))
  self.rects={(c,r):(28+4*c,self.tops[r],32+4*c,self.ends[r]) for c in range(26) for r in range(self.nrows)}
  self.forbidden={p:occupied_rows([rect]) for p,rect in self.rects.items()}
 def allowed(self,p,v,h,g):
  if p not in self.rects:return False
  l,t,r,b=self.rects[p]
  # Explicit TEST assumption: wall exemption only in own window's entry column
  # until the first ordinary cell satisfying the tested vertical margin.
  root_entry=p[0]==13 and (t<46+g if v==0 else b>146-g)
  return l>=28+h and r<=132-h and (root_entry or (t>=46+g and b<=146-g))
 def candidate_ok(self,paths,v,p,d,h,g):
  if not self.allowed(p,v,h,g):return False
  l,t,r,b=self.rects[p];box=((l,t-g,r+h,b+g),(l-h,t-g,r,b+g),(l-h,t,r+h,b+g),(l-h,t-g,r+h,b))[d]
  return not any(overlap(box,self.rects[q]) for path in paths for q in path)
 def rows(self,paths):
  rows=[ALL]*H
  for path in paths:
   for p in path:
    blocked=self.forbidden[p]
    for y in range(H):rows[y]&=blocked[y]
  return rows

def segment_count(path):
 ds=[D.index((b[0]-a[0],b[1]-a[1])) for a,b in zip(path,path[1:])]
 return sum(i==0 or d!=ds[i-1] for i,d in enumerate(ds))
def extend_fixture(grid,h,g,commands):
 paths=[[grid.roots[0]],[grid.roots[1]]];events=[];dirs=[2,3];runs=[1,1]
 for v,d,n in commands:
  for _ in range(n):
   c,r=paths[v][-1];dc,dr=D[d];p=c+dc,r+dr
   assert grid.candidate_ok(paths,v,p,d,h,g),(grid.name,v,p,d)
   if d!=dirs[v]:assert runs[v]>=2 and d//2!=dirs[v]//2
   runs[v]=runs[v]+1 if d==dirs[v] else 1;dirs[v]=d
   paths[v].append(p);events.append({'vine':v,'dir':d,'cell':p})
 rects=[grid.rects[p] for path in paths for p in path];topology,labels=components(grid.rows(paths))
 assert sorted(topology['component_sizes'])==direct_components(rects)
 return {'grid':grid.name,'h_margin_px':h,'v_margin_px':g,'paths':paths,'segments':[segment_count(p) for p in paths],'growth_events':events,'topology':topology,'all_steps_pass_local_geometry':True,'independent_BFS_agrees':True}

def svg(name,grid,paths,title):
 # Standalone geometric plot; no source image or game artwork is edited.
 scale=4;parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 760"><rect width="650" height="760" fill="white"/><text x="10" y="20" font-size="14">{title}</text><g transform="translate(30 35) scale(4)">', '<rect x="12" y="26" width="136" height="139" fill="#863d0b"/>','<rect x="28" y="46" width="104" height="100" fill="#cd9b3e"/>','<rect x="72" y="26" width="16" height="9" fill="black"/>','<rect x="72" y="156" width="16" height="9" fill="black"/>']
 for t in grid.tops:parts.append(f'<path d="M28 {t}H132" stroke="#deb978" stroke-width="0.2"/>')
 for c in range(27):parts.append(f'<path d="M{28+c*4} 46V146" stroke="#deb978" stroke-width="0.2"/>')
 for v,path in enumerate(paths):
  for i,p in enumerate(path):
   l,t,r,b=grid.rects[p];parts.append(f'<rect x="{l}" y="{t}" width="{r-l}" height="{b-t}" fill="#238d36" stroke="black" stroke-width="0.15"/>')
  l,t,r,b=grid.rects[path[-1]];parts.append(f'<text x="{l}" y="{t+3}" font-size="3" fill="white">{v}</text>')
 for x in (28,124):parts.append(f'<rect x="{x}" y="90" width="8" height="12" fill="none" stroke="#522477" stroke-width="0.6"/>')
 parts+=['</g><text x="10" y="750" font-size="13">Host fixture; not a ROM screenshot or approved new map.</text></svg>'];(OUT/name).write_text(''.join(parts))

def measure():
 main=(SRC/'main.asm').read_text();combat=(SRC/'combat.inc').read_text();gen=(SRC/'generate.py').read_text();vines=(SRC/'vines.inc').read_text()
 for needle in ('cmp #28','cmp #124','cmp #46','cmp #134'):assert needle in main
 for needle in ('cmp #28','cmp #125','cmp #46','cmp #135'):assert needle in combat
 assert re.search(r'DoorX\s+byte 28,124',combat)
 ims=[Image.open(ROOT/'inputs/original/assets/doors'/f'{n}.png').convert('RGB') for n in ('D00_CC','D01_OC','D02_CO','D03_OO')]
 floor=(205,155,62);assert all(ims[0].getpixel((x,y))==floor for x in range(28,132) for y in range(46,146))
 black={(x,y) for y in range(192) for x in range(160) if ims[0].getpixel((x,y))==(0,0,0)};black_boxes=[]
 for lo,hi in ((0,96),(96,192)):
  pts=[p for p in black if lo<=p[1]<hi];black_boxes.append([min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts)+1,max(y for x,y in pts)+1])
 changes=[]
 for i in (1,2,3):
  changed=[(x,y) for y in range(192) for x in range(160) if ims[i].getpixel((x,y))!=ims[0].getpixel((x,y))]
  changes.append({'state':i,'changed_pixels':len(changed),'all_changes_in_door_band':all(87<=y<105 for x,y in changed)})
 return {'pixel_coordinate_convention':'half-open rectangles, x color clocks, y scanlines','logical_actor_body':[8,12],'logical_floor_envelope':list(FLOOR),'floor_pixels':10400,'integer_anchor_bounds_inclusive':[28,46,124,134],'integer_anchor_count':W*H,'window_black_boxes':black_boxes,'door_band':[87,105],'door_spawn_anchors':[[28,90],[124,90]],'close_zone_anchor_x':[[28,29],[123,124]],'close_zone_anchor_y_inclusive':[76,104],'door_state_changes':changes,'legacy_grid':{'columns':14,'row_tops':[46,54,62,70,78,106,114,122,130,138],'cell_size':[4,8],'cells':140,'covered_body_pixels':4480,'missing_floor_pixels':5920,'door_gap_scanlines':20,'row_origin_phase_difference_mod8':4},'artwork_measurement_scope':'Source PNG pixels and logical AABBs; no TIA/native image correspondence or physical aspect ratio claim.'}

def sweep():
 results=[];sample_rects=[];checks=0
 for name in ('hybrid4x8','uniform4x4'):
  grid=Grid(name)
  for h,g in ((8,12),(8,16),(12,12),(12,16)):
   for seed in range(1,9):
    rng=random.Random(seed);paths=[[],[]];dirs=[2,3];runs=[0,0];events=[];bad=None;maximum_cells=maximum_segments=0;cuts=0;maxcp=0;cut_monotonic=True;max_cells_witness=max_segments_witness=None
    for tick in range(120):
     v=rng.randrange(2);before=grid.rows(paths)
     if len(paths[v])>1 and rng.random()<0.04:
      keep=rng.randrange(len(paths[v]));paths[v]=paths[v][:keep];cuts+=1;runs[v]=1 if paths[v] else 0
      if len(paths[v])>=2:dirs[v]=D.index((paths[v][-1][0]-paths[v][-2][0],paths[v][-1][1]-paths[v][-2][1]))
      # Root-only cut direction is left as inherited: not silently reset.
      after=grid.rows(paths);assert all((a&b)==a for a,b in zip(before,after));events.append([tick,v,'cut_keep',keep])
     elif not paths[v]:
      paths[v]=[grid.roots[v]];dirs[v]=2 if v==0 else 3;runs[v]=1;events.append([tick,v,'root'])
     else:
      d=dirs[v];run=runs[v]
      if run>=128:nd=(run&1) if d>=2 else 2|(run&1)
      elif run>=2 and rng.randrange(256)>=192:nd=rng.randrange(2) if d>=2 else 2|rng.randrange(2)
      else:nd=d
      c,r=paths[v][-1];dx,dy=D[nd];p=c+dx,r+dy
      if grid.candidate_ok(paths,v,p,nd,h,g):paths[v].append(p);runs[v]=1 if run>=128 or nd!=d else run+1;dirs[v]=nd;events.append([tick,v,'grow',nd,list(p)])
      else:runs[v]=129 if run==128 else 2 if run==129 else 128;events.append([tick,v,'fail',nd])
     if grid.rows(paths)!=before:
      topology,_=components(grid.rows(paths));checks+=1;maxcp=max(maxcp,len(topology['component_sizes']))
      if len(topology['component_sizes'])!=1 or topology['left_spawn_component']<0 or topology['right_spawn_component']<0:
       if bad is None:bad={'event':tick,'paths':[p[:] for p in paths],'topology':topology}
     nc=sum(map(len,paths));ns=sum(segment_count(p) for p in paths)
     if nc>maximum_cells:maximum_cells=nc;max_cells_witness={'event':tick,'paths':[p[:] for p in paths]}
     if ns>maximum_segments:maximum_segments=ns;max_segments_witness={'event':tick,'paths':[p[:] for p in paths]}
    if seed==1 and h==12 and g==16:sample_rects.append([grid.rects[p] for path in paths for p in path])
    results.append({'grid':name,'h_margin_px':h,'v_margin_px':g,'host_seed':seed,'scheduled_events':120,'cuts':cuts,'max_observed_cells':maximum_cells,'max_observed_segments':maximum_segments,'max_components':maxcp,'max_cells_witness':max_cells_witness,'max_segments_witness':max_segments_witness,'first_disconnection':bad,'events':events})
 for rects in sample_rects:
  got,_=components(occupied_rows(rects));assert sorted(got['component_sizes'])==direct_components(rects)
 return {'host_search_is_not_game_LFSR_reachability':True,'horizon_is_test_stop_not_vine_length_cap':True,'cases':len(results),'scheduled_events':len(results)*120,'graph_checks_after_state_change':checks,'disconnected_cases':sum(r['first_disconnection'] is not None for r in results),'cases_data':results}

def memory():
 out=[]
 for name in ('hybrid4x8','uniform4x4'):
  grid=Grid(name);n=grid.ncols*grid.nrows
  eligible={p for v in (0,1) for p in grid.rects if grid.allowed(p,v,12,16)}
  out.append({'grid':name,'full_spatial_cells':n,'union_dense_bytes':math.ceil(n/8),'owner_2bit_dense_bytes':math.ceil(2*n/8),'row_packed_union_bytes':4*grid.nrows,'PF_aligned_union_bytes':5*grid.nrows,'eligible_cells_under_unapproved_test_12_16':len(eligible),'eligible_only_union_bytes':math.ceil(len(eligible)/8),'naive_union_swap_total_RIOT_bytes_including_stack':120-30+math.ceil(n/8)+8,'these_are_encoding_costs_not_information_lower_bounds_or_reachable_maxima':True})
 return out

if __name__=='__main__':
 measured=measure();empty,_=components([ALL]*H);assert empty['component_sizes']==[8633];assert direct_components([])==[8633]
 positive=extend_fixture(Grid('hybrid4x8'),12,16,[(0,2,2),(0,1,4),(0,2,8),(1,3,2),(1,0,4),(1,3,8)])
 assert len(positive['topology']['component_sizes'])==1
 negative=extend_fixture(Grid('uniform4x4'),12,8,[(0,2,2),(0,1,4),(0,2,20)])
 assert len(negative['topology']['component_sizes'])>1
 svg('shared_crossing_fixture.svg',Grid('hybrid4x8'),positive['paths'],'T1 shared floor: both vines cross former region boundary')
 svg('naive_4px_clearance_failure.svg',Grid('uniform4x4'),negative['paths'],'T1 negative control: unscaled two-row margin leaves only 8px')
 search=sweep();result={'geometry':measured,'empty_room':empty,'shared_crossing_fixture':positive,'unscaled_margin_negative_control':negative,'bounded_host_search':search,'memory_envelopes':memory(),'scope':'T1 host geometry. No ROM implementation, no timing measurement, no game RNG reachability proof.'}
 (OUT/'geometry_results.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'empty_room':empty,'positive_topology':positive['topology'],'positive_cells':sum(map(len,positive['paths'])),'negative_topology':negative['topology'],'search_cases':search['cases'],'scheduled_events':search['scheduled_events'],'graph_checks':search['graph_checks_after_state_change'],'disconnected_cases':search['disconnected_cases'],'memory':memory()},indent=2))
