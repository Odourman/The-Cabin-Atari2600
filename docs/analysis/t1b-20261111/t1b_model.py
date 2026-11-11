"""Precise host model and local certificates; no game source or runtime code changes."""
from pathlib import Path
from functools import lru_cache
from collections import deque
import importlib.util,sys,hashlib,json
ROOT=Path(__file__).resolve().parent;REF=ROOT/'reference/t1';OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
old=sys.dont_write_bytecode;sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('t1_9523f98_geometry',REF/'analyze_geometry.py');t1=importlib.util.module_from_spec(spec);spec.loader.exec_module(t1);sys.dont_write_bytecode=old
Grid=t1.Grid;D=t1.D;H=12;V=16;BODY_W=8;BODY_H=12
C=frozenset((x,y) for x in range(28,125) for y in range(46,135))
def overlap(a,b):return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
def body(p):return (p[0],p[1],p[0]+8,p[1]+12)
def inside(a,b):return b[0]<=a[0] and b[1]<=a[1] and a[2]<=b[2] and a[3]<=b[3]
@lru_cache(None)
def forbidden(rect):
 l,t,r,b=rect
 return frozenset((x,y) for x in range(max(28,l-7),min(125,r)) for y in range(max(46,t-11),min(135,b)))
def guard(rect,d):
 l,t,r,b=rect
 return ((l,t-V,r+H,b+V),(l-H,t-V,r,b+V),(l-H,t,r+H,b+V),(l-H,t-V,r+H,b))[d]
def bypass(rect,d):
 l,t,r,b=rect
 if d==0:return {(x,y) for x in range(l,r+1) for y in (t-12,b)}|{(r,y) for y in range(t-12,b+1)}
 if d==1:return {(x,y) for x in range(l-8,r-7) for y in (t-12,b)}|{(l-8,y) for y in range(t-12,b+1)}
 if d==2:return {(x,y) for x in (l-8,r) for y in range(t,b+1)}|{(x,b) for x in range(l-8,r+1)}
 return {(x,y) for x in (l-8,r) for y in range(t-12,b-11)}|{(x,t-12) for x in range(l-8,r+1)}
def neighbors(points,eight=False):
 ds=[(dx,dy) for dx in (-1,0,1) for dy in (-1,0,1)] if eight else D
 return {p for x,y in points for dx,dy in ds if (p:=(x+dx,y+dy)) in C}
def connected(points):
 if not points:return False
 todo=set(points);q=deque([min(todo)]);todo.remove(q[0])
 while q:
  x,y=q.popleft()
  for dx,dy in D:
   p=x+dx,y+dy
   if p in todo:todo.remove(p);q.append(p)
 return not todo

def normal(g,p):
 l,t,r,b=g.rects[p]
 return l>=40 and r<=120 and t>=62 and b<=130

def entry_chain(g,v):
 p=g.roots[v];d=2 if v==0 else 3;chain=[p]
 while not normal(g,p):
  p=p[0]+D[d][0],p[1]+D[d][1];assert p in g.rects;chain.append(p)
 allowed={p for p in g.rects if g.allowed(p,v,H,V)}
 for i,p in enumerate(chain[:-1]):
  n={q for dx,dy in D if (q:=(p[0]+dx,p[1]+dy)) in allowed}
  expected={chain[i+1]}|({chain[i-1]} if i else set())
  assert n==expected,(g.name,v,p,n,expected)
 return chain

def local_certificate(g,v,parent,child,d):
 B=g.rects[child];RA=forbidden(g.rects[parent]) if parent is not None else frozenset();RB=forbidden(B);S=RB-RA;U=bypass(B,d);F=guard(B,d)
 checks={'nonempty_slab':bool(S),'bypass_within_domain':U<=C,'bypass_outside_new_obstacle':not(U&RB),'bypass_connected':connected(U),'slab_and_bypass_connected':connected(set(S)|U),'all_slab_bodies_inside_guard':all(inside(body(p),F) for p in S),'all_bypass_bodies_inside_guard':all(inside(body(p),F) for p in U),'all_free_exit_neighbors_in_bypass':neighbors(S)-set(S)-set(RA)<=U,'new_8_neighbors_not_near_parent_are_slab_or_bypass':neighbors(S,True)-neighbors(RA,True)<=set(S)|U,'bypass_within_8_neighbor_collar_of_cell':U<=neighbors(RB,True)}
 if not all(checks.values()):raise AssertionError((g.name,v,parent,child,d,checks))
 digest=lambda p:hashlib.sha256(json.dumps(sorted(p),separators=(',',':')).encode()).hexdigest()
 return {'grid':g.name,'vine':v,'parent':parent,'child':child,'direction':d,'slab_anchors':len(S),'bypass_anchors':len(U),'slab_sha256':digest(S),'bypass_sha256':digest(U),'checks':checks}

def owner_obstacles(g,paths):
 return [set().union(*(forbidden(g.rects[p]) for p in path)) if path else set() for path in paths]
@lru_cache(None)
def halo(rect):return frozenset(neighbors(forbidden(rect),True))
def snapshot(g,paths):
 topo,_=t1.components(g.rows(paths));a,b=owner_obstacles(g,paths)
 return {'paths':[p[:] for p in paths],'topology':topo,'owners_8_separated':not(a&(set().union(*(halo(g.rects[p]) for p in paths[1])) if paths[1] else set())),'cells':sum(map(len,paths)),'segments':sum(t1.segment_count(p) for p in paths)}
def checked_root(g,paths,v):
 p=g.roots[v];d=2 if v==0 else 3
 if paths[v] or not g.candidate_ok(paths,v,p,d,H,V):return False
 paths[v].append(p);return True
