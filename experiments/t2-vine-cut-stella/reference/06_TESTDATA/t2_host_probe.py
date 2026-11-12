#!/usr/bin/env python3
"""THE CABIN T2: independent host codec/protocol analysis, no ROM, no 6502 cycle claims.
Reference geometry: T1/T1B provisional common-floor hybrid4x8 and uniform4x4, H12/V16.
"""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass, field
import hashlib
import json
import math
import random
from pathlib import Path

DIRS = ((1,0),(-1,0),(0,1),(0,-1))
H,V = 12,16
BASE_NON_VINE_VARS = 90  # current RIOT 120 total less the current 30-byte VineMap only
RIOT=128
STACK_RESERVED=8

class Grid:
    def __init__(self,name):
        self.name=name
        self.tops=[46,54,62,70,78,86,94,102,106,114,122,130,138] if name=='hybrid4x8' else list(range(46,146,4))
        self.ends=self.tops[1:]+[146]
        self.nrows=len(self.tops)
        self.ncols=26
        self.roots=((13,0),(13,self.nrows-1))
        self.rects={(c,r):(28+4*c,self.tops[r],32+4*c,self.ends[r]) for c in range(self.ncols) for r in range(self.nrows)}
    def allowed(self,p,v):
        if p not in self.rects:return False
        l,t,r,b=self.rects[p]
        root_entry=p[0]==13 and (t<46+V if v==0 else b>146-V)
        return l>=28+H and r<=132-H and (root_entry or (t>=46+V and b<=146-V))
    @staticmethod
    def overlap(a,b):
        return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
    def candidate_ok(self,paths,v,p,d):
        if not self.allowed(p,v):return False
        l,t,r,b=self.rects[p]
        box=((l,t-V,r+H,b+V),(l-H,t-V,r,b+V),(l-H,t,r+H,b+V),(l-H,t-V,r+H,b))[d]
        return not any(self.overlap(box,self.rects[q]) for path in paths for q in path)
    def try_grow(self,paths,v,d):
        path=paths[v]
        if not path:
            if d!=(2 if v==0 else 3):return False
            q=self.roots[v]
        else:
            x,y=path[-1];q=(x+DIRS[d][0],y+DIRS[d][1])
        if not self.candidate_ok(paths,v,q,d):return False
        path.append(q)
        return True
    def valid(self,paths):
        for v,p in enumerate(paths):
            if p:
                assert p[0]==self.roots[v],p
                assert len(p)==len(set(p))
                assert all(self.allowed(q,v) for q in p)
                assert all((q[0]-r[0],q[1]-r[1]) in DIRS for r,q in zip(p,p[1:]))
        assert set(paths[0]).isdisjoint(paths[1])


def direction_bytes(path):
    """Lossless 2-bit directions, implicit fixed root, zero-padded to byte boundary.
    Number of cells is stored separately (2-byte length per vine).
    """
    dirs=[]
    for a,b in zip(path,path[1:]):
        delta=b[0]-a[0],b[1]-a[1]
        assert delta in DIRS
        dirs.append(DIRS.index(delta))
    out=bytearray(math.ceil(len(dirs)/4))
    for i,d in enumerate(dirs):out[i//4]|=d<<(6-2*(i%4))
    return bytes(out)

def direction_decode(payload,length,root):
    if length==0:return []
    if len(payload)!=math.ceil((length-1)/4):raise ValueError('wrong encoded length')
    out=[root]
    for i in range(length-1):
        d=(payload[i//4]>>(6-2*(i%4)))&3
        x,y=out[-1];dx,dy=DIRS[d];out.append((x+dx,y+dy))
    return out

def runs_bytes(path):
    """One byte per maximal direction run: high 2 bits direction, low 6 bits length.
    26x25 max straight run 25 moves; split if >=64 for generality.
    """
    ds=[DIRS.index((b[0]-a[0],b[1]-a[1])) for a,b in zip(path,path[1:])]
    out=[];i=0
    while i<len(ds):
        d=ds[i];n=0
        while i<len(ds) and ds[i]==d and n<63:
            i+=1;n+=1
        assert n>0
        out.append((d<<6)|n)
    return bytes(out)

def runs_decode(payload,length,root):
    if length==0:return []
    out=[root]
    for b in payload:
        d,n=b>>6,b&63
        if not n:raise ValueError('zero run')
        for _ in range(n):
            x,y=out[-1];dx,dy=DIRS[d];out.append((x+dx,y+dy))
    if len(out)!=length:raise ValueError('wrong decoded length')
    return out

def ownership_bitmap(paths,grid):
    """0=empty, 1=vine0, 2=vine1; does not encode order."""
    N=grid.nrows*grid.ncols
    b=bytearray(math.ceil(N*2/8))
    for v,path in enumerate(paths):
        for c,r in path:
            idx=r*grid.ncols+c;shift=6-2*(idx%4);off=idx//4
            assert ((b[off]>>shift)&3)==0
            b[off]|=(v+1)<<shift
    return bytes(b)

def union_bitmap(paths,grid):
    N=grid.nrows*grid.ncols;b=bytearray(math.ceil(N/8))
    for path in paths:
        for c,r in path:
            idx=r*grid.ncols+c;b[idx//8]|=1<<(7-idx%8)
    return bytes(b)

@dataclass
class AtomicModel:
    grid: Grid
    paths:list=field(default_factory=lambda:[[],[]])
    generation:int=0
    cache_generation:int=-1
    cache:dict=field(default_factory=dict)
    grace_ticks:list=field(default_factory=lambda:[0,0])
    def read_snapshot(self):
        if self.cache_generation!=self.generation:
            self.cache={'paths':tuple(tuple(p) for p in self.paths),
                        'tip':tuple(p[-1] if p else None for p in self.paths),
                        'union':union_bitmap(self.paths,self.grid),
                        'owner':ownership_bitmap(self.paths,self.grid),
                        'grace':tuple(self.grace_ticks)}
            self.cache_generation=self.generation
        return self.cache
    def transition(self,commands):
        """Host transaction: commands applied serially to draft, publish all at once.
        No reader gets intermediate draft. A grow checks after earlier changes.
        """
        draft=[list(p) for p in self.paths];grace=list(self.grace_ticks);results=[]
        for cmd in commands:
            if cmd[0]=='grow':
                _,v,d=cmd;ok=self.grid.try_grow(draft,v,d);results.append(['grow',v,ok])
            elif cmd[0]=='cut':
                _,v,cell=cmd
                if cell not in draft[v]:results.append(['cut',v,False]);continue
                idx=draft[v].index(cell);draft[v]=draft[v][:idx];grace[v]=150
                results.append(['cut',v,True])
            elif cmd[0]=='recover':
                _,v,ticks=cmd;grace[v]=max(0,grace[v]-ticks)
                results.append(['recover',v,grace[v]])
            else:raise ValueError(cmd)
        self.grid.valid(draft)
        self.paths=draft;self.grace_ticks=grace;self.generation+=1
        return results

def check_representation(grid,paths):
    grid.valid(paths)
    total=0
    for v,path in enumerate(paths):
        payload=direction_bytes(path)
        assert direction_decode(payload,len(path),grid.roots[v])==path
        runs=runs_bytes(path)
        assert runs_decode(runs,len(path),grid.roots[v])==path
        total+=len(payload)
    return {'path_cells':[len(p) for p in paths],
            'two_bit_direction_payload':sum(len(direction_bytes(p)) for p in paths),
            'run_payload':sum(len(runs_bytes(p)) for p in paths),
            'union_bitmap_bytes':len(union_bitmap(paths,grid)),
            'owner_bitmap_bytes':len(ownership_bitmap(paths,grid))}

def structural_bound(grid):
    N=grid.nrows*grid.ncols
    # Each cardinal cell can be owned at most once. F6 storage upper bound is conservative;
    # it is a representational capacity calculation, not maximum reachable G1 path.
    standard={'union_bits':math.ceil(N/8),'owner_bits':math.ceil(2*N/8),
              'direction_payload_upper_bytes':math.ceil((N-1)/4)+1,
              'run_payload_upper_bytes':N-1 if N>=2 else 0}
    eligible=set()
    for v in range(2):
        eligible.update(q for q in grid.rects if grid.allowed(q,v))
    Ne=len(eligible)
    standard['eligible_positions_under_provisional_G1']=Ne
    standard['eligible_union_bits']=math.ceil(Ne/8)
    standard['eligible_owner_bits']=math.ceil(2*Ne/8)
    standard['eligible_directions_payload_ub']=math.ceil((Ne-1)/4)+1
    standard['RIOT_variables_base_without_legacy_30_byte_map']=BASE_NON_VINE_VARS
    standard['RIOT_stack_reserved']=STACK_RESERVED
    standard['RIOT_capacity']=RIOT
    standard['naive_full_union_plus_path_plus_4_bytes_length_total']=BASE_NON_VINE_VARS+STACK_RESERVED+standard['union_bits']+standard['direction_payload_upper_bytes']+4
    standard['naive_eligible_union_plus_path_plus_4_bytes_length_total']=BASE_NON_VINE_VARS+STACK_RESERVED+standard['eligible_union_bits']+standard['eligible_directions_payload_ub']+4
    standard['naive_eligible_path_only_plus_4_bytes_length_total']=BASE_NON_VINE_VARS+STACK_RESERVED+standard['eligible_directions_payload_ub']+4
    return standard

def run(grid_name):
    grid=Grid(grid_name);rng=random.Random(17011 if grid_name=='hybrid4x8' else 17012)
    m=AtomicModel(grid);track=[];cases=0;attempts=0;cuts=0;grace_events=0
    totals=Counter();max_cells=0;max_size=0
    # Two distinct scripted opposite-room paths: T1 positive sample: top to lower, lower to upper.
    commands=([(0,2,2),(0,1,4),(0,2,8),(1,3,2),(1,0,4),(1,3,8)] if grid_name=='hybrid4x8'
              else [(0,2,5),(0,1,4),(0,2,4),(1,3,5),(1,0,4),(1,3,4)])
    m.transition([('grow',0,2),('grow',1,3)])
    for v,d,n in commands:
        for _ in range(n):
            out=m.transition([('grow',v,d)]);assert out[0][2]
    assert len(m.paths[0])==1+sum(n for v,d,n in commands if v==0) and len(m.paths[1])==1+sum(n for v,d,n in commands if v==1)
    positive=check_representation(grid,m.paths)
    # Cut each point from both paths (root, middle, tip included); guarantee no stale bitmap or tip.
    for v in range(2):
        for k in range(len(m.paths[v])):
            q=AtomicModel(grid,paths=[list(p) for p in m.paths]);old=q.read_snapshot();target=q.paths[v][k]
            assert q.transition([('cut',v,target)])[0][2]
            new=q.read_snapshot();assert q.paths[v]==m.paths[v][:k]
            assert old['union']!=new['union'] and old['owner']!=new['owner']
            assert new['tip'][v]==(m.paths[v][k-1] if k else None)
            assert new['grace'][v]==150
            assert direction_decode(direction_bytes(q.paths[v]),len(q.paths[v]),grid.roots[v])==q.paths[v]
            cuts+=1
    # Reproduce deterministic double growth stale-snapshot counterexample from T1B.
    if grid_name=='hybrid4x8':
        q=AtomicModel(grid);assert q.transition([('grow',0,2),('grow',1,3)])==[['grow',0,True],['grow',1,True]]
        for _ in range(8):assert q.transition([('grow',0,2)])[0][2]
        # Current state allows each separately but not both sequentially.
        assert grid.candidate_ok(q.paths,0,(13,9),2)
        assert grid.candidate_ok(q.paths,1,(13,11),3)
        r=q.transition([('grow',0,2),('grow',1,3)])
        assert r==[['grow',0,True],['grow',1,False]],r
    # Grace countdown, no footprint changes and no visible state change.
    pre=m.read_snapshot()['union'];m.transition([('recover',0,200),('recover',1,200)])
    assert m.read_snapshot()['union']==pre;grace_events+=1
    # Stateless host storage validation at every step, including roots regrowing after cuts.
    m=AtomicModel(grid)
    events=[]
    for step in range(3000):
        cmds=[]
        # two updates in one host logical transaction allowed if second checks updated terrain
        for _ in range(2 if step%7==0 else 1):
            v=rng.randrange(2)
            if m.paths[v] and rng.random()<0.22:
                cell=m.paths[v][rng.randrange(len(m.paths[v]))]
                cmds.append(('cut',v,cell))
            else:
                d=(2 if v==0 else 3) if not m.paths[v] else rng.randrange(4)
                cmds.append(('grow',v,d))
        old=m.read_snapshot();before=[p[:] for p in m.paths]
        results=m.transition(cmds);new=m.read_snapshot();grid.valid(m.paths)
        if old['paths']!=new['paths']:
            assert old['union']!=new['union'] or old['owner']!=new['owner']
        stats=check_representation(grid,m.paths)
        max_cells=max(max_cells,sum(stats['path_cells']))
        max_size=max(max_size,stats['two_bit_direction_payload'])
        totals['events']+=len(cmds)
        totals['accepted_growth']+=sum(x[0]=='grow' and x[2] for x in results)
        totals['rejected_growth']+=sum(x[0]=='grow' and not x[2] for x in results)
        totals['accepted_cuts']+=sum(x[0]=='cut' and x[2] for x in results)
        # Do not infer G1 global topology from this separate transaction/storage test.
        if step%200==0:events.append({'step':step,'paths':[len(p) for p in m.paths], 'results':results})
    # Randomized long-path *geometrically G1-accepted* stress; not exhaustive and
    # no claim that old game RNG would produce these host paths.
    stress_best=None
    for seed in range(100):
        srng=random.Random(9000+seed+(1000 if grid_name=='uniform4x4' else 0))
        q=[[],[]]
        for v in range(2):assert grid.try_grow(q,v,2 if v==0 else 3)
        for _ in range(500):
            available=[]
            for v in range(2):
                x,y=q[v][-1]
                for d,(dx,dy) in enumerate(DIRS):
                    if grid.candidate_ok(q,v,(x+dx,y+dy),d):available.append((v,d))
            if not available:break
            v,d=srng.choice(available)
            assert grid.try_grow(q,v,d)
        stats=check_representation(grid,q)
        if stress_best is None or sum(stats['path_cells'])>sum(stress_best['path_cells']):
            stress_best={**stats,'seed':seed,'path_positions':q}
    # Worst-shape serialization stress not asserted G1 compliant, only simple-path codec tests.
    serpent=[(c,r) for r in range(grid.nrows) for c in (range(grid.ncols) if r%2==0 else range(grid.ncols-1,-1,-1))]
    # A Hamiltonian snake is on common rectangular grid, but starts not at fixed root.
    # Re-root by building a separate serialization-only test; codec roots are arbitrary here.
    sdir=direction_bytes(serpent)
    assert direction_decode(sdir,len(serpent),serpent[0])==serpent
    srun=runs_bytes(serpent)
    assert runs_decode(srun,len(serpent),serpent[0])==serpent
    return {'grid':grid_name,'num_cells':len(grid.rects),'structural_memory':structural_bound(grid),
        'positive_fixture':positive,'all_prefix_cut_positions_tested':cuts,
        'random_transactions':3000,'transaction_attempts':dict(totals),
        'maximum_observed_joint_path_cells':max_cells,
        'maximum_observed_direction_bytes':max_size,
        'long_path_G1_host_stress':stress_best,
        'full_grid_snake_codec_only_not_G1':{'length':len(serpent),'two_bit_bytes':len(sdir),'runs_bytes':len(srun)},
        'atomic_cache_invalidated_and_rebuilt':True,
        'precise_6502_CPU_cycles_measured':False,
        'authentic_ROM_raster_or_collision_tested':False,
        'samples':events}

if __name__=='__main__':
    results={'reference':'T1 commit 9523f98e... and T1B commit 06efcce6... for temporary G1 geometry; this is independent host reimplementation',
             'scope':'T2 host serialisation and atomic-state semantic test only; no ROM, no 6502 cycle or verified hardware',
             'grids':[run('hybrid4x8'),run('uniform4x4')]}
    path=Path(__file__).with_name('T2_HOST_RESULTS.json')
    path.write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps([{k:v for k,v in r.items() if k not in ('samples',)} for r in results['grids']],indent=2))
