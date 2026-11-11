"""Counterexamples and bounded corroboration, never use connectivity as an acceptance gate."""
from t1b_model import *
import random,copy

def validate(g,paths):
 for v,path in enumerate(paths):
  assert not path or path[0]==g.roots[v]
  assert len(set(path))==len(path)
  for p in path:assert g.allowed(p,v,H,V)
  for a,b in zip(path,path[1:]):assert (b[0]-a[0],b[1]-a[1]) in D
 s=snapshot(g,paths);assert len(s['topology']['component_sizes'])==1,s
 assert s['owners_8_separated'];assert s['topology']['left_spawn_component']>=0 and s['topology']['right_spawn_component']>=0
 assert s['topology']['left_close_zone_free_anchors']==58 and s['topology']['right_close_zone_free_anchors']==58
 return s

def grow(g,paths,v,d):
 a=paths[v][-1];dx,dy=D[d];p=a[0]+dx,a[1]+dy
 if not g.candidate_ok(paths,v,p,d,H,V):return False
 paths[v].append(p);return True

def cut(g,paths,v,keep):
 assert 0<=keep<len(paths[v]);released=0
 # These deletions are a mathematical decomposition of one atomic suffix removal,
 # not a proposal to spread cutting across game frames.
 while len(paths[v])>keep:
  B=g.rects[paths[v][-1]];parent=paths[v][-2] if len(paths[v])>1 else None
  d=D.index((paths[v][-1][0]-parent[0],paths[v][-1][1]-parent[1])) if parent is not None else 2 if v==0 else 3
  S=set(forbidden(B))-(set(forbidden(g.rects[parent])) if parent is not None else set());U=bypass(B,d)
  a,b=owner_obstacles(g,paths);before=set(C)-a-b;assert U<=before
  paths[v].pop();a,b=owner_obstacles(g,paths);after=set(C)-a-b
  assert before<=after and after-before==S;assert connected(S|U);released+=len(S)
 return released

def initial(g,upper_steps):
 p=[[],[]];assert checked_root(g,p,0) and checked_root(g,p,1)
 for _ in range(upper_steps):assert grow(g,p,0,2)
 return p

def scenarios():
 g=Grid('hybrid4x8');cases={}
 # Existing T1 unchecked-root counterexample, followed by the checked-root repair.
 p=initial(g,9);stages=[{'event':'initial',**validate(g,p)}];cut(g,p,1,0);stages.append({'event':'cut_lower_root',**validate(g,p)})
 assert grow(g,p,0,2);stages.append({'event':'one_upper_growth',**validate(g,p)});before=copy.deepcopy(p)
 assert not checked_root(g,p,1);assert p==before;stages.append({'event':'checked_root_rejected',**validate(g,p)})
 unsafe=copy.deepcopy(p);unsafe[1]=[g.roots[1]];bad=snapshot(g,unsafe);assert sorted(bad['topology']['component_sizes'])==[3649,4005]
 assert sorted(bad['topology']['component_sizes'])==t1.direct_components([g.rects[x] for path in unsafe for x in path])
 cut(g,p,0,len(p[0])-1);stages.append({'event':'cut_upper_tip',**validate(g,p)});assert checked_root(g,p,1);stages.append({'event':'checked_root_now_accepted',**validate(g,p)})
 cases['root_regrowth']={'safe_checked_stages':stages,'unchecked_root_counterexample':bad,'gap_px':8,'not_a_reset_or_LFSR_reachability_claim':True}
 # NEW: both candidates pass the old snapshot; their simultaneous commit closes a gap.
 p=initial(g,8);pre=validate(g,p);candidates=[(0,(13,9),2),(1,(13,11),3)]
 assert all(g.candidate_ok(p,v,x,d,H,V) for v,x,d in candidates)
 simultaneous=copy.deepcopy(p)
 for v,x,d in candidates:simultaneous[v].append(x)
 bad=snapshot(g,simultaneous);assert sorted(bad['topology']['component_sizes'])==[3649,4005]
 assert sorted(bad['topology']['component_sizes'])==t1.direct_components([g.rects[x] for path in simultaneous for x in path])
 orders=[]
 for order in ((0,1),(1,0)):
  q=copy.deepcopy(p);accepted=[]
  for index in order:
   v,x,d=candidates[index];accepted.append(grow(g,q,v,d));validate(g,q)
  assert accepted==[True,False]
  orders.append({'order':order,'accepted':accepted,**snapshot(g,q)})
 cases['stale_double_growth']={'before':pre,'both_candidates_pass_same_snapshot':True,'candidates':candidates,'unsafe_simultaneous_result':bad,'safe_serial_orders':orders,'gap_after_unsafe_commit_px':8,'not_an_existing_two_region_ROM_defect_claim':True}
 return cases

def all_prefix_cuts():
 g=Grid('hybrid4x8');p=[[],[]];assert checked_root(g,p,0) and checked_root(g,p,1)
 for v,d,n in ((0,2,2),(0,1,4),(0,2,8),(1,3,2),(1,0,4),(1,3,8)):
  for _ in range(n):assert grow(g,p,v,d)
 validate(g,p);records=[]
 for a in range(len(p[0])+1):
  for b in range(len(p[1])+1):
   q=copy.deepcopy(p)
   if a<len(q[0]):cut(g,q,0,a)
   if b<len(q[1]):cut(g,q,1,b)
   s=validate(g,q);records.append({'retained_lengths':[a,b],'free_anchors':s['topology']['free_anchors'],'component_count':1,'owners_8_separated':True})
 assert len(records)==256
 return {'initial_paths':p,'all_256_prefix_pairs_safe':True,'cases':records}

def histories():
 records=[];graph_checks=0;terminal_deletions=0
 for name in ('hybrid4x8','uniform4x4'):
  for seed in range(1,9):
   g=Grid(name);rng=random.Random(seed);p=[[],[]];events=[];maxcells=0;counts={'roots_added':0,'roots_rejected':0,'growth_added':0,'growth_rejected':0,'suffix_cuts':0,'terminal_cells_deleted':0}
   for event in range(256):
    v=rng.randrange(2)
    if not p[v]:
     ok=checked_root(g,p,v);counts['roots_added' if ok else 'roots_rejected']+=1;events.append([event,v,'root',ok])
    elif rng.random()<0.12:
     keep=rng.randrange(len(p[v]));n=len(p[v])-keep;released=cut(g,p,v,keep);counts['suffix_cuts']+=1;counts['terminal_cells_deleted']+=n;terminal_deletions+=n;events.append([event,v,'cut_keep',keep,'freed_anchors',released])
    else:
     d=rng.randrange(4);ok=grow(g,p,v,d);counts['growth_added' if ok else 'growth_rejected']+=1;events.append([event,v,'grow',d,ok])
    s=validate(g,p);graph_checks+=1;maxcells=max(maxcells,s['cells'])
   # Independent brute-force oracle on each final state.
   final=validate(g,p);assert sorted(final['topology']['component_sizes'])==t1.direct_components([g.rects[x] for path in p for x in path])
   records.append({'grid':name,'host_seed':seed,'events_count':256,'counts':counts,'maximum_observed_cells':maxcells,'final':final,'events':events})
 return {'cases':len(records),'events':4096,'topology_checks':graph_checks,'terminal_deletion_checks':terminal_deletions,'no_global_connectivity_oracle_used_to_accept_a_transition':True,'broader_than_old_min_run_and_game_LFSR_policy':True,'finite_search_is_not_the_all_history_proof':True,'histories':records}

if __name__=='__main__':
 result={'counterexamples':scenarios(),'prefix_cut_exhaustion':all_prefix_cuts(),'bounded_corroboration':histories()}
 (OUT/'transition_results.json').write_text(json.dumps(result,indent=2)+'\n')
 h=result['bounded_corroboration'];summary={'unchecked_root_components':result['counterexamples']['root_regrowth']['unchecked_root_counterexample']['topology']['component_sizes'],'unsafe_double_growth_components':result['counterexamples']['stale_double_growth']['unsafe_simultaneous_result']['topology']['component_sizes'],'both_serial_orders_accept_only_first':True,'exhaustive_prefix_cut_pairs':256,'history_cases':h['cases'],'scheduled_events':h['events'],'terminal_deletions_checked':h['terminal_deletion_checks'],'history_invariants_preserved':True}
 print(json.dumps(summary,indent=2))
