"""CPU-level regression for stale MonsterBlock on chase direction refresh.
Actual F6 bank0 Combat and bank2 DirStrip; not Stella or a complete game test.
"""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import json
import re

root=Path(__file__).resolve().parents[1]

def symbols(bank):
    out={}
    for line in (root/'build'/f'bank{bank}.sym').read_text().splitlines():
        m=re.match(r'^([A-Za-z_][\w]*)\s+([0-9a-fA-F]{4})',line)
        if m:out[m[1]]=int(m[2],16)
    return out
s0,s2=symbols(0),symbols(2)

def call(cpu,syms,name,a=None):
    cpu.sp=0xff;cpu.stPushWord(0x1ff);cpu.pc=syms[name]
    if a is not None:cpu.a=a
    fire=cpu.memory[0x0c]
    for _ in range(7000):
        cpu.step();cpu.memory[0x0c]=fire
        if cpu.pc==0x200:return cpu.a
    raise AssertionError('No RTS for '+name)

# A vine at row 3, col 10 occupies pixel x88..91 and y70..77.
vr=bytearray(30);vr[3*3+1]|=1<<(10-8+4)
b0=MPU();b0.memory[0xf000:0x10000]=(root/'build/bank0.bin').read_bytes()
b0.memory[s0['Rand']]=0x5a
b2=MPU();b2.memory[0xf000:0x10000]=(root/'build/bank2.bin').read_bytes()
b2.memory[s2['VineMap']:s2['VineMap']+30]=vr

def blocked(x,y,d):
    b2.memory[s2['V0']]=x;b2.memory[s2['V1']]=y
    return call(b2,s2,'DirStrip',d)

assert blocked(80,70,1)==0,'LEFT must be free'
assert blocked(80,70,0)==1,'RIGHT must be blocked from x80'
call(b0,s0,'InitCombat')
b0.memory[s0['MonsterX']]=80;b0.memory[s0['MonsterY']]=70
b0.memory[s0['HP']]=3;b0.memory[s0['MonsterBlock']]=0
b0.memory[s0['ChaseDir']]=1;b0.memory[s0['Speed']]=255
b0.memory[s0['SpeedAcc']]=255;b0.memory[s0['Tick']]=15
b0.memory[s0['PlayerX']]=100;b0.memory[s0['PlayerY']]=70
b0.memory[s0['Direction']]=15;b0.memory[0x0c]=0x80
call(b0,s0,'Combat')
first={'new_chase_direction':b0.memory[s0['ChaseDir']],
       'x_after_decision':b0.memory[s0['MonsterX']], 'previous_block':0}
assert first['new_chase_direction']==0,first
assert first['x_after_decision']==79,('Movement must use the old mask-tested direction on the decision frame',first)
xs=[first['x_after_decision']]
for frame in range(20):
    x=b0.memory[s0['MonsterX']]
    d=b0.memory[s0['ChaseDir']]
    b0.memory[s0['MonsterBlock']]=blocked(x,70,d)
    call(b0,s0,'Combat')
    xs.append(b0.memory[s0['MonsterX']])
assert max(xs)<=80,('monster entered vine after refresh',xs)
assert 80 in xs,('monster must approach blocked boundary',xs)
print(json.dumps({'status':'PASS','test':'stale MonsterBlock direction update',
'first_decision':first,'x_positions_20_updates':xs,
'scope':'actual bank0 and bank2 instructions, simulated CPU only'},indent=2))
