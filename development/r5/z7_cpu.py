"""Exhaustive size-specific rectangle oracle and edge/knockback/drag tests."""
from pathlib import Path
import sys,json,collections,hashlib,random,itertools
p=Path(__file__).with_name('directed.py');ns={'__file__':str(p.resolve())}
exec(p.read_text().split('# All length classes, persistent damage, reset and hit-only sound.')[0],ns)
M,S,rom=ns['Mem'],ns['S'],ns['rom'];root=ns['root']
cfg=json.loads((root/'monster_size.json').read_text());H=cfg['height'];L,R=cfg['opaque_bounds'];MX,MY=cfg['max_x'],cfg['max_y']
C=collections.Counter();rng=random.Random(4039)
def init():
    m=M();m.phase('Game',3,'WaitOver',3)
    for o in (0,1):m.set('DoorTimer',255,o)
    return m
def actor(m,x,y,hp=1,o=0):
    m.set('MonsterX',x,o);m.set('MonsterY',y,o);m.set('HP',hp,o);m.set('MonX',hp,o)
def overlap(gx,gy,mx,my):
    return gx<mx+R+1 and gx+8>mx+L and gy<my+H and gy+12>my
for gx,gy in [(48,44),(0,0),(96,88)]:
    for mx in range(MX+1):
        for my in range(MY+1):
            m=init();m.set('GirlX',gx);m.set('GirlY',gy);actor(m,mx,my)
            m.call('Contact',bank=3)
            assert bool(m.get('Dead'))==overlap(gx,gy,mx,my),(gx,gy,mx,my)
            C['contact_position_cases']+=1
# Every relative attack position and each aim, both monster slots, including misses.
for ax,dx,dy in zip(range(8),[8,-8,0,0,6,6,-6,-6],[2,2,12,-8,10,-6,10,-6]):
    for mx in range(24,65):
        for my in range(14,65):
            m=init();m.set('GirlX',40);m.set('GirlY',40);m.set('Aim',ax);actor(m,mx,my,2,1)
            rx,ry=40+dx,40+dy
            hit=rx<mx+R+1 and rx+8>mx+L and ry<my+H and ry+8>my
            m.m[12]=0;m.call('Fire',bank=3)
            assert (m.get('HP',1)==1)==hit,(ax,mx,my)
            assert bool(m.get('SndA'))==hit
            C['axe_position_cases']+=1
# All X/Y legal positions, all four cardinal steps, plus diagonal knockback
# at perimeter; no wrap or wall overlap.
for x,y in itertools.product(range(MX+1),range(MY+1)):
    if x not in (0,1,MX-1,MX) and y not in (0,1,MY-1,MY):continue
    for d,(dx,dy) in enumerate([(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]):
        m=init();actor(m,x,y);m.set('Actor',0);m.set('Stun',9);m.set('Knock',d)
        m.call('MonsterAdvance',x=0,y=d,bank=3)
        exp=(x+dx,y+dy) if 0<=x+dx<=MX and 0<=y+dy<=MY else (x,y)
        assert (m.get('MonsterX'),m.get('MonsterY'))==exp
        C['edge_step_cases']+=1
for d in (0,1):
    for seed in range(1,256):
        m=init();m.set('Rand',seed);m.call('EnterMonster',x=d,bank=3)
        assert m.get('MonsterX',d)==(MX if d else 0)
        assert m.get('MonsterY',d)==cfg['config']['MON_SPAWN_Y']+d
        assert m.get('DoorOpen',d) and 1<=m.get('HP',d)<=5
        C['spawn_cases']+=1
# Actual rank rectangle probe and 3-in-4 drag; use all 16 paths, actual prefixes.
for pid,path in enumerate(ns['paths']):
    for _ in range(100):
        m=init();o=pid//8;ns['setvine'](m,o,pid,len(path))
        x=rng.randrange(MX);y=rng.randrange(MY+1);actor(m,x,y);m.set('Actor',0)
        m.set('MonsterDrag',3)
        hit=any(ns['rect_hit'](q,x+1+L,y,R-L+1,H) for q in path)
        m.call('MonsterAdvance',x=0,y=0,bank=3)
        assert m.get('MonsterX')==(x if hit else x+1),(pid,x,y,hit,m.get('MonsterX'))
        C['rank_drag_cases']+=1
# Byte bounds and opaque shape geometry (not a gameplay occurrence rate).
def points(sprite,scale,shift,flip):
    return {(x*scale+k+shift,y) for y,v in enumerate(sprite) for x in range(8) if v&(128>>(7-x if not flip else x)) for k in range(scale)}
raw=rom[0]
missed=empty=hits=0
for pose,flip,gp,gf in itertools.product((5,6,12),(0,1),(0,1,2),(0,1)):
    a=S[0]['Sprite'+str(pose)]-0xf000
    mo=points(raw[a:a+H],cfg['scale'],cfg['scale']-1,flip)
    assert min(x for x,y in mo)>=L and max(x for x,y in mo)<=R
    a=S[0]['Sprite'+str(gp)]-0xf000
    girl=points(raw[a:a+12],1,0,gf)
    for dx in range(-R-2,10-L):
        for dy in range(-H-1,14):
            vis=bool(girl & {(x+dx,y+dy) for x,y in mo})
            logical=overlap(0,0,dx,dy)
            hits+=logical;empty+=logical and not vis;missed+=vis and not logical
C['geometry_logical_contacts']=hits;C['geometry_empty_contacts']=empty;C['geometry_visible_missed']=missed
assert missed==0
result=dict(C);result.update(sha256=hashlib.sha256(b''.join(rom)).hexdigest(),geometry_empty_fraction=empty/hits,config=cfg)
Path('size-cpu-results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
