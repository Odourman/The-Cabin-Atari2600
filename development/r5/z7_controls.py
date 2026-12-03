"""C3-specific native 6502 instruction tests (CPU model, not TIA emulation)."""
from pathlib import Path
import collections, json
p=Path(__file__).with_name('directed.py')
ns={'__file__':str(p.resolve())}
exec(p.read_text().split('# All length classes, persistent damage, reset and hit-only sound.')[0],ns)
M=ns['Mem']; S=ns['S']; counts=collections.Counter()
size=json.loads((Path(__file__).resolve().parents[2]/'fullgame/monster_size.json').read_text());H=size['height'];L,R=size['opaque_bounds']
def step(m): return m.phase('Game',3,'WaitOver',3)
def coords(m): return tuple(m.get(k) for k in ('GirlX','GirlY','XFrac','YFrac'))
def records(m): return tuple(m.get(k) for k in ('BestNormalMin','BestNormalSec','BestExpertMin','BestExpertSec'))
def init(mode=0):
    m=M();m.m[0x282]=0xBF|mode;step(m);assert m.get('RunMode')==mode
    return m
def settime(m,mins,secs):m.set('MinBin',mins);m.set('SecBin',secs)
def finish(m,mins,secs):
    settime(m,mins,secs);m.set('Dead',71);step(m);assert m.get('Dead')==72
    assert (m.get('MinBin'),m.get('SecBin'))==(mins,secs)
for joy,aim in [(7,0),(11,1),(13,2),(14,3),(5,4),(6,5),(9,6),(10,7)]:
    for mode in (0,64):
        for held in (False,True):
            m=init(mode);m.m[0x280]=(joy<<4)|15;m.m[12]=0
            start=coords(m);step(m);assert coords(m)==start;assert m.get('Swing')==6;assert m.get('SwingAim')==aim;assert m.get('Walk')==0
            if not held:m.m[12]=128
            for n in range(5):
                step(m);assert coords(m)==start and m.get('Walk')==0
            step(m)
            assert m.get('Swing')==0
            if held:
                assert coords(m)==start and m.get('Walk')==0
                m.m[12]=128;step(m)
            assert coords(m)!=start and m.get('Walk')==1
            counts['six_frame_lock_cases']+=1
        # All eight directions and neutral last aim across an active swing.
        m=init(mode);m.m[0x280]=(joy<<4)|15;m.m[12]=0;step(m);start=coords(m)
        m.m[0x280]=0xff;m.m[12]=128;step(m);assert coords(m)==start and m.get('Aim')==aim and m.get('SwingAim')==aim
        m.m[0x280]=(((11 if aim==0 else 7)<<4)|15);step(m)
        assert coords(m)==start and m.get('SwingAim')==aim and m.get('Aim')==(1 if aim==0 else 0)
        m.phase('SelectRender',3,'Logic',1);assert m.get('SwingAim')==aim
        counts['aim_latch_cases']+=1
# Held autorepeat: cooldown expiry re-locks before motion.
m=init();m.m[0x280]=0x7f;m.m[12]=0;step(m)
for i in range(13):step(m)
a=coords(m);step(m);assert coords(m)==a and m.get('Swing')==6;counts['autorepeat']+=1
# Release/repress while cooldown nonzero remains an attack and stops immediately.
m=init();m.m[0x280]=0x7f;m.m[12]=0;step(m);m.m[12]=128;step(m);m.m[12]=0;a=coords(m);step(m);assert coords(m)==a and m.get('Swing')==6;counts['repress']+=1
# Contact precedence: approach from all cardinal directions, at exact non-contact edge or already inside.
for joy,aim,dx,dy in [(7,0,8-L,0),(11,1,-R-1,0),(13,2,0,12),(14,3,0,-H)]:
    for lethal in (False,True):
        m=init();m.m[0x280]=(joy<<4)|15;m.m[12]=0
        m.set('MonsterX',m.get('GirlX')+dx-(1 if lethal and dx>0 else -1 if lethal and dx<0 else 0))
        m.set('MonsterY',m.get('GirlY')+dy-(1 if lethal and dy>0 else -1 if lethal and dy<0 else 0))
        m.set('HP',1);m.set('Speed',0);a=coords(m);step(m)
        assert coords(m)==a and bool(m.get('Dead'))==lethal
        assert m.get('MonsterHits')==(0 if lethal else 1)
        counts['contact_precedence_cases']+=1
# Border and drag: lock must also leave fractional accumulators unchanged.
for x,y in [(0,0),(96,88),(0,88),(96,0),(48,44)]:
    for joy in (7,11,13,14,5,6,9,10):
        m=init();m.set('GirlX',x);m.set('GirlY',y);m.set('XFrac',127);m.set('YFrac',129)
        ns['setvine'](m,0,0,12);m.m[0x280]=(joy<<4)|15;m.m[12]=0;a=coords(m);step(m)
        assert coords(m)==a and m.get('Swing')==6;counts['border_vine_fraction_lock_cases']+=1
# FIRE changing between CPU instructions must never permit a moved attack.
class ChangingFire(M):
    def __init__(self,first):
        super().__init__();self.first=first;self.fire_reads=0;self.armed=False
    def __getitem__(self,a):
        if a==12 and self.armed:
            self.fire_reads+=1
            return self.first if self.fire_reads==1 else (128 if self.first==0 else 0)
        return super().__getitem__(a)
for first in (0,128):
    m=ChangingFire(first);step(m);m.m[0x280]=0x7f;m.armed=True;a=coords(m);step(m)
    assert m.fire_reads==1
    assert bool(m.get('Swing'))==(first==0) and (coords(m)==a)==(first==0)
    counts['asynchronous_fire_latch_cases']+=1
# Actual cold reset clears all four records. Console reset preserves them.
m=M();m.m[0xf0:0xf5]=b'\x11\x22\x33\x44\xc0';m.phase('Reset',0,'Frame',0);assert records(m)==(0,0,0,0);counts['cold_reset']+=1
for mode in (0,64):
    m=init(mode);o=0 if mode==0 else 2
    for mins,secs in [(0,59),(0,58),(0,59),(1,0),(1,1),(99,59),(99,58)]:
        old=records(m);finish(m,mins,secs);want=list(old)
        want[o:o+2]=max(tuple(old[o:o+2]),(mins,secs));assert records(m)==tuple(want)
        # Fire never restarts, changing physical difficulty after death never retags run.
        m.m[12]=0;m.m[0x282]^=64;step(m);assert records(m)==tuple(want) and m.get('Dead')>=72 and m.get('RunMode')==mode
        # A held reset is still a new run at 00:00; repeated resets preserve both records.
        m.m[0x282]=(0xBE|mode)
        for i in range(3):step(m);assert records(m)==tuple(want) and m.get('Dead')==0 and (m.get('MinBin'),m.get('SecBin'))==(0,0)
        m.m[0x282]=0xBF|mode;m.m[12]=128;counts['record_compare_reset_cases']+=1
# Both records coexist; mixed run is ineligible; aborted death/reset does not update.
m=init(0);finish(m,2,30);m.m[0x282]=0xFE;step(m);m.m[0x282]=0xFF;finish(m,3,40);assert records(m)==(2,30,3,40)
m.m[0x282]=0xBE;step(m);m.m[0x282]=0xBF;step(m);m.m[0x282]=0xFF;step(m);assert m.get('RunMode')==0xC0
m.m[0x282]=0xBF;step(m);assert m.get('RunMode')==0x80
finish(m,99,59);assert records(m)==(2,30,3,40);counts['mixed_mode_cases']+=1
m.m[0x282]=0xBE;step(m);m.m[0x282]=0xBF;settime(m,99,59);m.set('Dead',71);m.m[0x282]=0xBE;step(m);assert records(m)==(2,30,3,40);counts['aborted_death_reset']+=1
# Clock cap and rollover.
m=init();settime(m,0,59);m.set('FrameCnt',59);step(m);assert (m.get('MinBin'),m.get('SecBin'))==(1,0)
settime(m,99,59);m.set('FrameCnt',59);step(m);assert (m.get('MinBin'),m.get('SecBin'))==(99,59);counts['clock_cases']+=2
# C4 supersedes only C3 sprite references; retain all control/result tests.
rom=ns['rom'][0]
for i,w in zip(size['sprite_ids'],size['poses']):
    a=S[0]['Sprite'+str(i)]-0xf000;assert rom[a:a+H]==bytes(b for x in w for b in (x,x));counts['sprite_reference_cases']+=1
print(json.dumps(dict(counts),indent=2));Path('c3-controls-results.json').write_text(json.dumps(dict(counts),indent=2)+'\n')
