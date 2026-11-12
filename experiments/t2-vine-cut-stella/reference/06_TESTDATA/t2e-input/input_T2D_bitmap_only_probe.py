#!/usr/bin/env python3
"""THE CABIN T2D host-only proof-obligation probe.

Grounded in T1/T1B provisional G1 geometry, H=12/V=16.
No Atari ROM, DASM, py65 or actual 6502 timing claims.
Test whether ONE union occupancy bitmap losslessly identifies two rooted,
non-branching, G1-clearance-conforming vines, including root regrowth and cuts.
"""
from __future__ import annotations
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

D = ((1,0),(-1,0),(0,1),(0,-1))
H,V=12,16
OUT=Path(__file__).resolve().parent

class Grid:
    def __init__(self,kind):
        self.kind=kind
        self.tops=[46,54,62,70,78,86,94,102,106,114,122,130,138] if kind=='hybrid4x8' else list(range(46,146,4))
        self.ends=self.tops[1:]+[146]
        self.nrows=len(self.tops)
        self.roots=((13,0),(13,self.nrows-1))
        self.rects={(c,r):(28+4*c,self.tops[r],32+4*c,self.ends[r]) for r in range(self.nrows) for c in range(26)}
        self.eligible=tuple(sorted((p for p in self.rects if self.allowed(p,0) or self.allowed(p,1)),key=lambda p:(p[1],p[0])))
        self.index={p:i for i,p in enumerate(self.eligible)}
        self.bytelen=(len(self.eligible)+7)//8
    def allowed(self,p,v):
        if p not in self.rects:return False
        l,t,r,b=self.rects[p]
        root_entry=(p[0]==13 and (t<46+V if v==0 else b>146-V))
        return l>=28+H and r<=132-H and (root_entry or (t>=46+V and b<=146-V))
    @staticmethod
    def overlap(a,b):return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
    def accept(self,paths,v,p,d):
        if not self.allowed(p,v):return False
        l,t,r,b=self.rects[p]
        guard=((l,t-V,r+H,b+V),(l-H,t-V,r,b+V),(l-H,t,r+H,b+V),(l-H,t-V,r+H,b))[d]
        return not any(self.overlap(guard,self.rects[q]) for path in paths for q in path)
    def grow(self,paths,v,d):
        if not paths[v]:
            if d!=(2 if v==0 else 3):return False
            p=self.roots[v]
        else:
            x,y=paths[v][-1];dx,dy=D[d];p=(x+dx,y+dy)
        if not self.accept(paths,v,p,d):return False
        paths[v].append(p)
        return True

class OneBitmap:
    def __init__(self,g):
        self.g=g;self.bits=bytearray(g.bytelen)
    def has(self,p):
        n=self.g.index.get(p)
        return bool(n is not None and (self.bits[n>>3]&(1<<(7-(n&7)))))
    def put(self,p,yes):
        i=self.g.index[p];m=1<<(7-(i&7))
        if yes:self.bits[i>>3]|=m
        else:self.bits[i>>3]&=(255-m)
    def encode(self,paths):
        self.bits=bytearray(self.g.bytelen)
        for path in paths:
            for p in path:
                assert not self.has(p)
                self.put(p,True)
    def neighbors(self,p):
        x,y=p
        return [(x+dx,y+dy) for dx,dy in D if self.has((x+dx,y+dy))]
    def reconstruct(self):
        """Only union bits and known fixed roots. No encoded directions or ownership."""
        paths=[];visited=set();edges=0;max_degree=0
        for root in self.g.roots:
            path=[]
            if self.has(root):
                p=root;prior=None
                while True:
                    if p in visited:raise AssertionError(('cycle or vines joined',p))
                    visited.add(p);path.append(p)
                    ns=self.neighbors(p);max_degree=max(max_degree,len(ns))
                    if len(ns)>2:raise AssertionError(('branch',p,ns))
                    after=[q for q in ns if q!=prior]
                    if len(after)>1:raise AssertionError(('ambiguous path',p,prior,after))
                    if not after:break
                    q=after[0]
                    if prior is None and q == prior:raise AssertionError
                    prior,p=p,q;edges+=1
            paths.append(path)
        all_bits={p for p in self.g.eligible if self.has(p)}
        if visited!=all_bits:raise AssertionError(('unrooted component',len(visited),len(all_bits)))
        return paths,{'max_degree':max_degree,'traversed_edges':edges}
    def truncate_stream(self,cell):
        """Single-pass bitmap-only root-to-tip clip, with constant-sized local state.

        Walk each rooted chain in turn. Before clearing a cell, compute next
        neighbor so no deleted cell is needed to continue traversal. The sole
        live bitmap is not observable by rendering or collision *until this
        host transaction completes*. Not a 6502 cycle measurement.
        """
        if not self.has(cell):return None,0,{'cells_scanned':0,'adjacency_queries':0,'bit_clears':0}
        scanned=0;neighborprobes=0;clears=0
        for v,root in enumerate(self.g.roots):
            if not self.has(root):continue
            p=root;prev=None;removing=False
            while True:
                scanned+=1
                x,y=p
                # Simple fixed four-direction candidate query. Counts 4 logical
                # queries even where the neighbor is physically absent.
                neighborprobes+=4
                following=[(x+dx,y+dy) for dx,dy in D
                           if (x+dx,y+dy)!=prev and self.has((x+dx,y+dy))]
                if len(following)>1:raise AssertionError(('branch',p,following))
                q=following[0] if following else None
                if p==cell:removing=True
                if removing:self.put(p,False);clears+=1
                if q is None:break
                prev,p=p,q
            if removing:
                return v,clears,{'cells_scanned':scanned,'adjacency_queries':neighborprobes,'bit_clears':clears}
        raise AssertionError('Occupied cell not reachable from either root')

    def truncate(self,cell):
        """Bitmap-only suffix cut, no explicit order cache; discover the root then clear suffix.
        This is a *host reference*, NOT an Atari routine or timing result.
        All geometry reads occur after logical cut completes.
        """
        before,cost=self.reconstruct()
        owners=[v for v,path in enumerate(before) if cell in path]
        if not owners:return None,0,cost
        assert len(owners)==1
        v=owners[0];k=before[v].index(cell)
        count=len(before[v])-k
        for p in before[v][k:]:self.put(p,False)
        after,summary=self.reconstruct()
        assert after[v]==before[v][:k]
        assert after[1-v]==before[1-v]
        return v,count,{'visited_edges':cost['traversed_edges'],'max_degree':max(cost['max_degree'],summary['max_degree'])}

def adjacency_certificate(g):
    """For every locally possible addition, test that every non-parent
    CARDINAL neighbor rectangle falls inside the mandatory G1 clearance
    guard. Therefore an accepted addition cannot attach to a second occupied
    neighbor, regardless of the rest of the existing valid world.
    No actual global world states are enumerated by this certificate.
    """
    cases=0;neighbor_obligations=0;root_cases=0
    for v in (0,1):
        for p in g.eligible:
            if not g.allowed(p,v):continue
            for d,(dx,dy) in enumerate(D):
                if p==g.roots[v]:
                    if d!=(2 if v==0 else 3):continue
                    parent=None
                    root_cases+=1
                else:
                    parent=(p[0]-dx,p[1]-dy)
                    if parent not in g.rects or not g.allowed(parent,v):continue
                    # Parents not in guard in physically permitted orthogonal edge.
                    # A hypothetical existing parent overlapping the guard means
                    # this transition is impossible and is excluded explicitly.
                l,t,r,b=g.rects[p]
                guard=((l,t-V,r+H,b+V),(l-H,t-V,r,b+V),(l-H,t,r+H,b+V),(l-H,t-V,r+H,b))[d]
                if parent is not None and g.overlap(guard,g.rects[parent]):continue
                cases+=1
                for ddx,ddy in D:
                    neighbor=(p[0]+ddx,p[1]+ddy)
                    if neighbor==parent or neighbor not in g.index:continue
                    neighbor_obligations+=1
                    if not g.overlap(guard,g.rects[neighbor]):
                        raise AssertionError(('uncovered adjacent neighbor',g.kind,v,p,d,neighbor))
    return {'checked_possible_local_additions':cases,
            'checked_nonparent_cardinal_neighbors':neighbor_obligations,
            'roots_examined':root_cases,
            'any_nonparent_neighbor_would_be_rejected':True,
            'scope':'local geometry only, plus induction rooted simple paths; no full-state or 6502 test'}

def audit(g,paths,bm):
    expected=set(paths[0])|set(paths[1]);actual={p for p in g.eligible if bm.has(p)}
    assert expected==actual,(g.kind,expected^actual)
    reconstruction,stat=bm.reconstruct()
    assert reconstruction==paths,(g.kind,paths,reconstruction)
    for v,path in enumerate(paths):
        if not path:continue
        assert path[0]==g.roots[v]
        assert len(set(path))==len(path)
        assert all(g.allowed(q,v) for q in path)
        assert all((q[0]-p[0],q[1]-p[1]) in D for p,q in zip(path,path[1:]))
    return stat

def run_random(g,seed,steps=512):
    rng=random.Random(seed);paths=[[],[]];bm=OneBitmap(g);ctr=Counter();maxcells=0;maxrank=0;max_degree=0
    max_cut=0;max_walk=0
    for t in range(steps):
        v=rng.randrange(2)
        r=rng.random()
        if not paths[v] or r<.68:
            if paths[v]:
                dirs=list(range(4));rng.shuffle(dirs)
                if t%5==0:dirs.sort(key=lambda d:g.grow if False else d) # no constraint / deterministic shuffle
                ok=False
                for d in dirs:
                    q=paths[v][-1][0]+D[d][0],paths[v][-1][1]+D[d][1]
                    if g.accept(paths,v,q,d):
                        paths[v].append(q);bm.put(q,True);ok=True;break
            else:
                ok=g.grow(paths,v,2 if v==0 else 3)
                if ok:bm.put(paths[v][-1],True)
            ctr['growth_accept' if ok else 'growth_reject']+=1
        else:
            idx=rng.randrange(len(paths[v]));cell=paths[v][idx]
            cut_owner,n,stat=bm.truncate_stream(cell)
            assert cut_owner==v
            assert n==len(paths[v])-idx
            paths[v]=paths[v][:idx]
            ctr['cuts']+=1;max_cut=max(max_cut,n);max_walk=max(max_walk,stat['cells_scanned'])
        status=audit(g,paths,bm)
        max_degree=max(max_degree,status['max_degree'])
        maxcells=max(maxcells,sum(map(len,paths)));maxrank=max(maxrank,max(map(len,paths)))
    return {'seed':seed,'events':steps,'counts':dict(ctr),'max_combined_cells':maxcells,'max_single_rank_cells':maxrank,'max_graph_degree':max_degree,'max_cut_cells':max_cut,'max_edges_traversed_before_cut':max_walk}

def long_grow(g,seed,iterations=1000):
    rng=random.Random(seed);paths=[[],[]];bm=OneBitmap(g);best=0;best_paths=[[],[]]
    for step in range(iterations):
        # Avoid doing all history cuts each frame: grow greedily, occasionally reset by cutting a suffix
        v=rng.randrange(2)
        dirs=list(range(4));rng.shuffle(dirs);did=False
        for d in dirs:
            if not paths[v]:
                d=2 if v==0 else 3
                did=g.grow(paths,v,d)
                if did:bm.put(paths[v][-1],True)
                break
            x,y=paths[v][-1];dx,dy=D[d];p=(x+dx,y+dy)
            if g.accept(paths,v,p,d):paths[v].append(p);bm.put(p,True);did=True;break
        if not did and paths[v]:
            k=rng.randrange(len(paths[v]));cell=paths[v][k];owner,n,_=bm.truncate_stream(cell);assert owner==v
            paths[v]=paths[v][:k]
        if step%10==0:audit(g,paths,bm)
        if sum(map(len,paths))>best:
            best=sum(map(len,paths));best_paths=[q[:] for q in paths]
    audit(g,paths,bm)
    return best,best_paths

def sampled_collision_audit(g,paths,bm,positions):
    """Independent AABB 8x12 collision query versus bits after logical update.
    Not a measurement of original DirStrip sampling or TIA rendering.
    """
    ref_rects=[g.rects[p] for path in paths for p in path]
    check_rects=[g.rects[p] for p in g.eligible if bm.has(p)]
    num=0
    for x,y in positions:
        for dx,dy in D:
            ax=x+dx;ay=y+dy;box=(ax,ay,ax+8,ay+12)
            a=any(g.overlap(box,r) for r in ref_rects)
            b=any(g.overlap(box,r) for r in check_rects)
            assert a==b,(g.kind,(x,y),(dx,dy))
            num+=1
    return num

def invalid_encoding_controls(g):
    """Reject an orphan and a cardinal branch; both are invalid G1 states."""
    controls={}
    b=OneBitmap(g); b.put((13,3 if g.kind=='hybrid4x8' else 5),True)
    try:b.reconstruct(); controls['orphan_rejected']=False
    except AssertionError:controls['orphan_rejected']=True
    b=OneBitmap(g)
    p=(13,3 if g.kind=='hybrid4x8' else 5)
    for q in (g.roots[0],)+tuple((13,r) for r in range(1,p[1]+1))+( (p[0]-1,p[1]),(p[0]+1,p[1]) ):
        b.put(q,True)
    try:b.reconstruct(); controls['branch_rejected']=False
    except AssertionError:controls['branch_rejected']=True
    assert all(controls.values())
    return controls

def stress_cut_all(g, commands):
    paths=[[],[]]
    for v,d,num in commands:
        for _ in range(num):
            if not paths[v]:assert g.grow(paths,v,2 if v==0 else 3)
            else:
                x,y=paths[v][-1];dx,dy=D[d];p=x+dx,y+dy
                assert g.accept(paths,v,p,d),(g.kind,v,d,num,p)
                paths[v].append(p)
    baseline=OneBitmap(g);baseline.encode(paths);audit(g,paths,baseline)
    maxsteps=0;checked=0
    for v in range(2):
        for k,cell in enumerate(paths[v]):
            b=OneBitmap(g);b.encode(paths)
            own,n,stat=b.truncate_stream(cell)
            exp=[x[:] for x in paths];exp[v]=exp[v][:k]
            audit(g,exp,b);assert own==v and n==len(paths[v])-k
            maxsteps=max(maxsteps,stat['cells_scanned']);checked+=1
    return {'path_sizes':list(map(len,paths)),'cases':checked,'max_edges_before_cut':maxsteps}

if __name__=='__main__':
    result={'test_type':'host_only_bitmap_uniqueness_and_suffix_cut','assumptions':'G1 provisional H=12/V=16; not locked canon','status':'host_PASS; full Atari 6502 timing INCONCLUSIVE','models':{}}
    for kind in ('hybrid4x8','uniform4x4'):
        g=Grid(kind)
        recs=[run_random(g,seed,256) for seed in range(1,129)]
        longest=[long_grow(g,seed,500) for seed in range(1,33)]
        witness=max(longest,key=lambda x:x[0])[1]
        hardest={'witness_cells':list(map(len,witness)),'total':sum(map(len,witness)),'all_cut_positions':0,'max_cells_traversed':0,'max_neighbor_queries':0,'max_bit_clears':0}
        for vine,path in enumerate(witness):
            for i,cell in enumerate(path):
                bb=OneBitmap(g);bb.encode(witness)
                own,n,steps=bb.truncate_stream(cell)
                expected=[q[:] for q in witness];expected[vine]=expected[vine][:i]
                audit(g,expected,bb);assert own==vine and n==len(path)-i
                hardest['all_cut_positions']+=1
                hardest['max_cells_traversed']=max(hardest['max_cells_traversed'],steps['cells_scanned'])
                hardest['max_neighbor_queries']=max(hardest['max_neighbor_queries'],steps['adjacency_queries'])
                hardest['max_bit_clears']=max(hardest['max_bit_clears'],steps['bit_clears'])
        result['models'][kind]={
            'eligible_cells':len(g.eligible),'bitmap_bytes':g.bytelen,
            'reference_old_non_map_vars_bytes':90,'reference_stack_bytes':8,
            'naive_total_bytes':90+g.bytelen+8,
            'seeds':len(recs),'events':sum(q['events'] for q in recs),
            'cuts':sum(q['counts'].get('cuts',0) for q in recs),
            'growth_accept':sum(q['counts'].get('growth_accept',0) for q in recs),
            'growth_reject':sum(q['counts'].get('growth_reject',0) for q in recs),
            'max_cells_in_random_histories':max(q['max_combined_cells'] for q in recs),
            'max_single_rank_in_random_histories':max(q['max_single_rank_cells'] for q in recs),
            'max_cut_length_in_random_histories':max(q['max_cut_cells'] for q in recs),
            'max_graph_degree':max(q['max_graph_degree'] for q in recs),
            'max_cells_in_long_greedy_histories':max(a for a,_ in longest),
            'long_greedy_witness_cut_exhaustion':hardest,
            'all_reconstructions_identical':True,'all_bitmap_only_cuts_equivalent':True,
            'local_adjacency_certificate':adjacency_certificate(g),
            'invalid_G1_encoding_controls':invalid_encoding_controls(g),
            'not_a_worst_case_reachability_bound':True,
            'per_seed':recs,
        }
    hybrid=Grid('hybrid4x8')
    # T1 constructive example: 15 cells per vine, old region boundary crossed.
    fixture0=[(13,r) for r in range(0,3)]+[(c,2) for c in range(12,8,-1)]+[(9,r) for r in range(3,11)]
    fixture1=[(13,r) for r in range(12,9,-1)]+[(c,10) for c in range(14,18)]+[(17,r) for r in range(9,1,-1)]
    fx=[fixture0,fixture1]
    bm=OneBitmap(hybrid);bm.encode(fx);audit(hybrid,fx,bm)
    baseline=tuple(bytes(bm.bits))
    visited=0;maxqueries=0;collision_queries=0
    for vine,path in enumerate(fx):
        for k,p in enumerate(path):
            bb=OneBitmap(hybrid);bb.bits=bytearray(baseline)
            owner,n,stat=bb.truncate_stream(p)
            exp=[x[:] for x in fx];exp[vine]=exp[vine][:k]
            audit(hybrid,exp,bb)
            # Explicit sample of legal actor anchors, including both doors and around cut cell.
            positions=[(28,90),(124,90),(76,90),(80,60),(80,110),(60,70),(110,120),
                       (max(28,min(124,28+4*p[0]-8)),max(46,min(134,hybrid.tops[p[1]]-11)))]
            collision_queries+=sampled_collision_audit(hybrid,exp,bb,positions)
            assert owner==vine and n==len(path)-k
            visited+=1;maxqueries=max(maxqueries,stat['adjacency_queries'])
    result['two_vine_T1_fixed_fixture']={'cells':sum(map(len,fx)),'all_cut_positions':visited,'max_candidate_neighbor_queries':maxqueries,'roundtrip_without_path_bytes':True,'sampled_AABB_collision_queries_after_cuts':collision_queries}
    (OUT/'BITMAP_ONLY_RESULTS.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    for k,r in result['models'].items():
        print(k,'cells',r['eligible_cells'],'bytes',r['bitmap_bytes'],'RIOT total',r['naive_total_bytes'],'seeds',r['seeds'],'events',r['events'],'cuts',r['cuts'],'max degree',r['max_graph_degree'],'greedy max',r['max_cells_in_long_greedy_histories'])
