#!/usr/bin/env python3
"""THE CABIN VINE-GEOMETRY-PoC1: pure logic / NOT 6502 or Stella.

Research geometry feasibility model: a shared 16x12 bit-packed grid with two
unbranched vine paths. The reference model's Python `path` lists are deliberate
extra bookkeeping; their RAM cost is NOT included in the 24-byte bitset count.
This prototype does not claim to establish a workable Atari 2600 kernel, code
size, CPU time, game visibility, or final player/monster collision behaviour.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import argparse, json, random

WIDTH=16
HEIGHT=12
NBYTES=WIDTH*HEIGHT//8  # 24 bytes pure occupancy
ROOTS=((8,0),(8,HEIGHT-1))
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))
INITIAL_DIRECTIONS=(2,3)

def adjacent4(a:tuple[int,int],b:tuple[int,int])->bool:
    return abs(a[0]-b[0])+abs(a[1]-b[1])==1

@dataclass
class Vine:
    cells:list[tuple[int,int]]=field(default_factory=list)
    heading:int=0
    straight:int=0
    growth_steps:int=0
    stalls:int=0
    cut_count:int=0

class Field:
    def __init__(self, seed:int):
        self.seed=seed
        self.rng=random.Random(seed)
        self.bits=bytearray(NBYTES)
        self.vines=[Vine(heading=i) for i in INITIAL_DIRECTIONS]
        self.growth_attempts=0
        self._check()

    @staticmethod
    def _byte_bit(cell:tuple[int,int])->tuple[int,int]:
        x,y=cell
        if not (0<=x<WIDTH and 0<=y<HEIGHT):
            raise ValueError(f'out-of-bounds {cell}')
        idx=y*WIDTH+x
        return idx//8,1<<(idx%8)

    @staticmethod
    def allowed(cell:tuple[int,int], vine_index:int)->bool:
        x,y=cell
        if not (1<=x<=14 and 0<=y<HEIGHT):return False
        # Rows near the doors and side walls: conservative provisional obstacle
        # corridor, not an approved final measured playfield collision mask.
        if 4<=y<=7 and (x<=2 or x>=13):return False
        # Bottom/top anchors cannot be reused by the other vine.
        if cell==ROOTS[1-vine_index]:return False
        return True

    def occupied(self,cell:tuple[int,int])->bool:
        b,v=self._byte_bit(cell)
        return bool(self.bits[b]&v)

    def _set(self,cell:tuple[int,int],occupied:bool):
        b,v=self._byte_bit(cell)
        if occupied:self.bits[b]|=v
        else:self.bits[b]&=(~v & 255)

    def _candidate_ok(self, point:tuple[int,int],vine_index:int)->bool:
        if not self.allowed(point,vine_index) or self.occupied(point):return False
        # Rule critical for using only occupancy bits in the ROM: the new cell
        # must have exactly one occupied 4-neighbour: the current tip. A second
        # adjacent vine or a loop that touches its older body is rejected.
        prior=self.vines[vine_index].cells[-1]
        found=[]
        for dx,dy in DIRECTIONS:
            neighbour=(point[0]+dx,point[1]+dy)
            if 0<=neighbour[0]<WIDTH and 0<=neighbour[1]<HEIGHT and self.occupied(neighbour):
                found.append(neighbour)
        return found==[prior] or (len(found)==1 and found[0]==prior)

    def _pick_order(self,vine:Vine)->list[int]:
        h=vine.heading
        perp=[(2,3),(2,3),(0,1),(0,1)][h]
        p=list(perp)
        self.rng.shuffle(p)
        # Mostly go straight; turn only occasionally after a longer run.
        if vine.straight>=3 and self.rng.randrange(8)==0:
            return [p[0],h,p[1]]
        return [h,p[0],p[1]]

    def grow(self, vine_index:int)->bool:
        self.growth_attempts+=1
        v=self.vines[vine_index]
        if not v.cells:
            root=ROOTS[vine_index]
            self._set(root,True)
            v.cells.append(root)
            v.growth_steps+=1
            self._check()
            return True
        x,y=v.cells[-1]
        for h in self._pick_order(v):
            dx,dy=DIRECTIONS[h]
            c=(x+dx,y+dy)
            if self._candidate_ok(c,vine_index):
                v.straight=(v.straight+1 if h==v.heading else 1)
                v.heading=h
                v.cells.append(c)
                self._set(c,True)
                v.growth_steps+=1
                self._check()
                return True
        v.stalls+=1
        self._check()
        return False

    def cut(self,vine_index:int,cell_index:int)->int:
        """Cut out the target cell and all cells beyond it; retain the root."""
        v=self.vines[vine_index]
        if not v.cells or not (0<=cell_index<len(v.cells)):
            raise ValueError('invalid cut point')
        keep=max(1,cell_index)
        tail=v.cells[keep:]
        for cell in tail:self._set(cell,False)
        del v.cells[keep:]
        v.cut_count+=1
        v.straight=0
        if len(v.cells)>1:
            a,b=v.cells[-2],v.cells[-1]
            v.heading=DIRECTIONS.index((b[0]-a[0],b[1]-a[1]))
        else:v.heading=INITIAL_DIRECTIONS[vine_index]
        self._check()
        return len(tail)

    def _check(self):
        assert len(self.bits)==24
        union=set()
        for idx,v in enumerate(self.vines):
            if not v.cells:continue
            assert v.cells[0]==ROOTS[idx]
            assert len(set(v.cells))==len(v.cells)
            assert all(self.allowed(c,idx) for c in v.cells)
            for j,c in enumerate(v.cells):
                assert c not in union,('vine overlap',self.seed,idx,c)
                own_neighbours=[q for q in v.cells if adjacent4(c,q)]
                expected=([v.cells[j-1]] if j else [])+([v.cells[j+1]] if j+1<len(v.cells) else [])
                assert sorted(own_neighbours)==sorted(expected),('self touching',idx,c,own_neighbours,expected)
                assert self.occupied(c),('lost bit',c)
            union.update(v.cells)
        for c in self.vines[0].cells:
            for d in self.vines[1].cells:
                assert not adjacent4(c,d),('vine contact',c,d)
        occupancy={(x,y) for y in range(HEIGHT) for x in range(WIDTH) if self.occupied((x,y))}
        assert occupancy==union,('map inconsistency',self.seed)

    def summary(self)->dict:
        return {'seed':self.seed,'grid':[WIDTH,HEIGHT],'map_bytes':len(self.bits),
                'lengths':[len(v.cells) for v in self.vines],
                'grow_steps':[v.growth_steps for v in self.vines],
                'stalls':[v.stalls for v in self.vines],
                'cuts':[v.cut_count for v in self.vines],
                'map_hex':self.bits.hex(),
                'paths':[v.cells for v in self.vines],
                'scope':'host-side geometry oracle only; not a ROM, not Stella, not independent verification'}

def demo(seed:int=1,steps:int=28)->dict:
    field=Field(seed)
    for n in range(steps):
        field.grow(0)
        field.grow(1)
        if n in (12,22):
            for v in (0,1):
                if len(field.vines[v].cells)>=6:
                    field.cut(v,len(field.vines[v].cells)//2)
    return field.summary()

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--seed',type=int,default=1)
    ap.add_argument('--steps',type=int,default=28)
    args=ap.parse_args()
    print(json.dumps(demo(args.seed,args.steps),indent=2))