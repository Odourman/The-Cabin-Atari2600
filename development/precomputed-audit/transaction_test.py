"""P2 exact-ROM frame transaction audit. No changes to ROM source.
Diagnostic initial states; actual assembled Logic through F6 switch to AfterLogic.
"""
from pathlib import Path
import json,collections
root=Path(__file__).resolve().parents[2]/'precomputed'
env={'__file__':str(root/'cpu_test.py')}
exec((root/'cpu_test.py').read_text().split('stats=collections.Counter()')[0],env)
Mem,MPU,paths,S,setvine,state=map(env.get,('Mem','MPU','paths','S','setvine','state'))
stats=collections.Counter()
D=((1,0),(-1,0),(0,1),(0,-1))
def frame(m,joy=255,fire=False):
    m.m[0x280]=joy;m.m[0x282]=255;m.m[0x0c]=0 if fire else 128
    m.bank=1;c=MPU(memory=m,pc=S[1]['Logic']);c.sp=255
    while not(m.bank==0 and c.pc==S[0]['AfterLogic']):
        c.step();assert c.processorCycles<10000,hex(c.pc)
    assert c.sp==255
    stats['max_frame_logic_stack']=max(stats['max_frame_logic_stack'],256-m.low)
    return c.processorCycles
def init(i,n):
    m=Mem();o=i//8;setvine(m,o,i,n);setvine(m,o^1,(o^1)*8,0)
    for k,v in [('InitFlag',1),('Tick',1),('Timer',200),('GirlX',25),('GirlY',6),('MonX',0),('MonY',7),('Rand',87)]:m.set(k,v)
    m.set('Timer',200,1);return m
def adjacency(target,p):
    for d,(dx,dy) in enumerate(D):
        g=target[0]-dx,target[1]-dy
        if 0<=g[0]<26 and 0<=g[1]<13 and g not in p:return g,d
    return None
for i,p in enumerate(paths):
    for k,q in enumerate(p):
        adj=adjacency(q,p)
        if not adj:continue
        g,d=adj;m=init(i,len(p));o=i//8
        m.set('GirlX',g[0]);m.set('GirlY',g[1]);m.set('Aim',d)
        m.set('MonX',255);m.set('MonY',255)
        n=frame(m,fire=True)
        assert state(m,o)==p[:k] and m.get('Cuts')==1
        # Same-frame actual collision consumer, and current row zero staging.
        m.set('QX',q[0]);m.set('QY',q[1]);hit=m.call('HitCell')
        assert not(hit.p&1)
        for v in range(2):m.set('RowIdx',m.get('Base',v),v)
        prep=m.call('PrepFirst',bank=0)
        stats['cut_input_transactions']+=1
        stats['max_cut_frame_logic_cycles']=max(stats['max_cut_frame_logic_cycles'],n)
        stats['max_aftercut_collision_cycles']=max(stats['max_aftercut_collision_cycles'],hit.processorCycles)
        stats['max_firstrow_prepare_cycles']=max(stats['max_firstrow_prepare_cycles'],prep.processorCycles)
        stats['max_cut_logic_plus_firstrow']=max(stats['max_cut_logic_plus_firstrow'],n+prep.processorCycles)
for i,p in enumerate(paths):
    o=i//8
    # Force real monster-priority branch while captured, then test held-fire and exact three edges.
    m=init(i,8);m.set('Captured',o+1);m.set('GirlX',10);m.set('GirlY',6);m.set('Aim',0);m.set('MonX',11);m.set('MonY',6)
    frame(m,fire=True)
    assert m.get('MonHits')==1 and m.get('Edges')==0 and m.get('Captured')==o+1
    frame(m);m.set('MonX',0);m.set('MonY',7)
    for e in (1,2,3):
        frame(m,fire=True)
        if e<3:
            assert m.get('Edges')==e and m.get('Captured')==o+1
            for _ in range(20):frame(m,fire=True)
            assert m.get('Edges')==e and m.get('Captured')==o+1
            frame(m)
        else:assert m.get('Captured')==0 and m.get('Edges')==0 and state(m,o)==p[:7] and m.get('Safe',o)==1
    stats['monster_priority_three_edge_cases']+=1
    # Actual movement into a safe/unsafe tip, no host implementation of capture.
    for safe in (0,1):
        m=init(i,8);target=p[7];adj=adjacency(target,p[:8])
        if not adj:continue
        g,d=adj;m.set('GirlX',g[0]);m.set('GirlY',g[1]);m.set('Tick',7);m.set('Safe',safe,o)
        frame(m,joy=255^([128,64,32,16][d]))
        assert m.get('Captured')==(0 if safe else o+1)
        assert (m.get('GirlX'),m.get('GirlY'))==g
        stats['safe_tip_movement_cases']+=1
    for n in range(len(p)):
        m=init(i,n);m.set('Owner',o);m.set('MonX',p[n][0]);m.set('MonY',p[n][1])
        m.call('Grow');assert state(m,o)==p[:n]
        stats['monster_blocks_growth']+=1
        # Busy actual logic with normal movement, monster step and prospective growth.
        m=init(i,n);m.set('Tick',15 if o==0 else 16);m.set('Timer',1,o)
        cyc=frame(m,joy=191)
        stats['max_growth_frame_logic_cycles']=max(stats['max_growth_frame_logic_cycles'],cyc)
        stats['growth_frame_logic_cases']+=1
print(json.dumps(dict(stats),indent=2))
Path('transaction-results.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
