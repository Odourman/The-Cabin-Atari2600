"""Strict input oracle and matched audio register regression on actual assembled F6 bytes."""
from pathlib import Path
import sys,hashlib,collections,json
p=Path(__file__).with_name('directed.py')
ns={'__file__':str(p.resolve())}
exec(p.read_text().split('# All length classes, persistent damage, reset and hit-only sound.')[0],ns)
M,S,rom=ns['Mem'],ns['S'],ns['rom']
counts=collections.Counter()
def step(m): return m.phase('Game',3,'WaitOver',3)
def coords(m): return tuple(m.get(k) for k in ('GirlX','GirlY','XFrac','YFrac'))
def init(mode=0):
    m=M();m.m[0x282]=0xBF|mode;step(m)
    for o in (0,1):m.set('DoorTimer',255,o)
    return m
def check(m,fire,joy):
    before=coords(m);s=m.get('Swing');cool=m.get('Cool');prev=m.get('PrevFire')
    m.m[0x280]=(joy<<4)|15;m.m[12]=0 if fire else 128
    step(m)
    assert not m.get('Dead')
    locked=fire or s>1
    attack=fire and (not prev or cool<=1)
    if locked:
        assert coords(m)==before and not m.get('Walk'),(fire,s,cool,joy,before,coords(m))
        counts['locked_frames']+=1
    elif joy!=15 and 10<=before[0]<=86 and 10<=before[1]<=78:
        assert coords(m)!=before and m.get('Walk')==1
        counts['first_eligible_motion']+=1
    assert m.get('Swing')==(6 if attack else max(0,s-1))
    assert m.get('Cool')==(14 if attack else max(0,cool-1))
    if attack:counts['attack_onsets']+=1
    counts['input_oracle_frames']+=1
    return attack
joys=[7,11,13,14,5,6,9,10,15]
for mode in (0,64):
    for joy in joys:
        for x,y in [(48,44),(0,0),(96,88),(0,88),(96,0),(20,16)]:
            m=init(mode);m.set('GirlX',x);m.set('GirlY',y)
            m.set('XFrac',127);m.set('YFrac',129)
            ns['setvine'](m,0,0,12)
            starts=[i for i in range(57) if check(m,True,joy)]
            assert starts==[0,14,28,42,56],starts
            for _ in range(7):check(m,False,joy)
            counts['long_hold_cases']+=1
    for cool in range(15):
        for swing in range(7):
            for joy in joys:
                m=init(mode);m.set('Cool',cool);m.set('Swing',swing);m.set('PrevFire',1)
                m.set('XFrac',193);m.set('YFrac',31)
                check(m,True,joy)
                counts['cooldown_swing_cases']+=1
    m=init(mode)
    for i in range(112):check(m,i%9 not in (2,3),joys[i%9])
    counts['direction_repress_cases']+=1
# Byte-level preservation and matching event register sequences.
base=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(base).hexdigest()=='d7e45241458da5694184a27c5bc31c6b984138a0ab43c5d1b56a771cf6cb743a'
built=b''.join(rom);assert len(built)==16384
gate=3*4096+0x10b
assert base[gate:gate+8]==bytes.fromhex('a5 93 f0 04 a5 94 d0 01')
assert built[gate:gate+8]==bytes.fromhex('10 06 ea ea ea ea ea ea')
allowed=set(range(gate,gate+8))
# Optional panel checkpoints have only the two explicitly allowed table slices.
for name in ('WallLeft','WallRightCode'):
    a=S[0][name]-0xf000
    for d in range(4):
        for row in (5,6):allowed.add(a+16*d+row)
diff=[i for i,(a,b) in enumerate(zip(base,built)) if a!=b]
allowed.update((0x34b,0x34e,0x351)) # cycle-identical right hinge masks and branch
assert set(diff)<=allowed,diff
assert built[4096:12288]==base[4096:12288]
class AudioMem(M):
    def __init__(self):super().__init__();self.audio=[]
    def __setitem__(self,a,v):
        if a in (0x15,0x16,0x17,0x18,0x19,0x1a):self.audio.append((a,v))
        super().__setitem__(a,v)
def events():
    out={}
    for e in ('hit','miss','spawn','door','death'):
        m=AudioMem();step(m);m.audio.clear()
        m.set('GirlX',40);m.set('GirlY',40);m.set('Aim',0)
        if e=='hit':
            m.set('HP',2);m.set('MonsterX',48);m.set('MonsterY',42);m.m[12]=0;m.call('Fire',bank=3)
        elif e=='miss':
            m.m[12]=0;m.call('Fire',bank=3);assert not m.audio
        elif e=='spawn':
            m.call('EnterMonster',x=0,bank=3)
        elif e=='door':
            m.set('GirlX',0);m.set('GirlY',44);m.set('DoorOpen',1,0);m.call('DoorTouch',bank=3)
        else:
            m.set('HP',1);m.set('MonsterX',40);m.set('MonsterY',40);m.call('Contact',bank=3);assert m.get('Dead')
        first=list(m.audio)
        if e!='miss':assert first,e
        frames=[]
        for i in range(55):
            m.audio.clear();m.call('UpdateSound',bank=3);frames.append(list(m.audio))
        out[e]=dict(onset=first,frames=frames)
    return out
candidate=events()
saved=rom[:];rom[:]=[base[i:i+4096] for i in range(0,16384,4096)]
reference=events();rom[:]=saved
assert candidate==reference
counts['matched_sfx_events']=5
Path('strict-results.json').write_text(json.dumps(dict(counts,changed_rom_bytes=len(diff),changed_offsets=[hex(i) for i in diff],sha256=hashlib.sha256(built).hexdigest(),audio=candidate),indent=2))
print(json.dumps(dict(counts,changed_rom_bytes=len(diff)),indent=2))
