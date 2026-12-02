"""Directed RAM fixtures for emulator-only raster tests; never used in gameplay."""
from pathlib import Path
import json,sys,itertools
root=Path(__file__).resolve().parents[2]/'fullgame'
p=Path(__file__).with_name('directed.py');ns={'__file__':str(p.resolve())}
exec(p.read_text().split('# All length classes, persistent damage, reset and hit-only sound.')[0],ns)
M,S=ns['Mem'],ns['S'];size=json.loads((root/'monster_size.json').read_text())
MX,MY,H=size['max_x'],size['max_y'],size['height']
D=Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
data=[];rows=[]
def make(x,y,pose,flip,door,kind='single'):
    m=M();m.phase('Game',3,'WaitOver',3)
    # Construct initialized legal state; freeze progression for this one frame.
    for o in (0,1):
        m.set('DoorTimer',255,o);m.set('Timer',255,o);m.set('Speed',0,o);m.set('SpeedAcc',0,o);m.set('DoorOpen',(door>>o)&1,o)
    m.set('GirlX',0 if x>MX//2 else 96);m.set('GirlY',44);m.set('Walk',0);m.set('Facing',0)
    m.set('Tick',8*pose);m.set('MonDir',255);m.set('HP',1);m.set('MonX',1);m.set('MonsterX',x);m.set('MonsterY',y);m.set('ChaseDir',flip)
    if kind=='two' or kind=='axe' or kind=='contention':
        m.set('HP',2,1);m.set('MonX',2,1);m.set('MonsterX',MX-x,1);m.set('MonsterY',MY-y,1);m.set('ChaseDir',1-flip,1)
    if kind in ('axe','contention'):
        m.set('Swing',6);m.set('SwingAim',1 if m.get('GirlX') else 0)
        if kind=='axe':m.set('MonDir',0) # next md=1 => axe
    if kind=='vines':
        ns['setvine'](m,0,0,12);ns['setvine'](m,1,8,12)
        # use compatible prefixes from catalogue, not fabricated spans
        t=ns['j']['thresholds'][0];nb=min(12,t[12])
        ns['setvine'](m,1,8,nb)
        m.set('Timer',255);m.set('Timer',255,1)
    data.append(bytes(m.m[128:245]));rows.append(dict(frame=11+len(rows),x=x,y=y,pose=pose,flip=flip,doors=door,kind=kind))
for door,pose,flip,y,x in itertools.product(range(4),range(2),range(2),range(MY+1),(0,MX//2,MX)):
    make(x,y,pose,flip,door)
for x,pose,flip in itertools.product(range(MX+1),range(2),range(2)):
    make(x,min(MY,40),pose,flip,x%4)
for kind,door,pose,flip,x,y in itertools.product(('two','axe','contention','vines'),range(4),range(2),range(2),(0,MX//2,MX),(0,MY//2,MY)):
    make(x,y,pose,flip,door,kind)
(D/'fixture-ram.bin').write_bytes(b''.join(data));(D/'fixtures.json').write_text(json.dumps(rows,indent=2))
(D/'fixture-count.txt').write_text(str(len(rows))+'\n')
print('directed fixture count',len(rows))
