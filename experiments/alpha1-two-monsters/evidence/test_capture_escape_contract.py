#!/usr/bin/env python3
"""Real bank0/bank2 6502 CPU regression for capture/escape contract.

Checks capture from each window immediately blocks movement, held fire never
auto-escapes, three distinct presses do, monster hits take priority and do
not count towards freeing the girl. Developer CPU tests, not independent TIA.
"""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import re,json

ROOT=Path(__file__).resolve().parents[1]
ROM=(ROOT/'build/TheCabin_NTSC_F6.bin').read_bytes()
def syms(bank):
    out={}
    for l in (ROOT/'build'/f'bank{bank}.sym').read_text().splitlines():
        m=re.match(r'^(\w+)\s+([0-9a-fA-F]{4})',l)
        if m:out[m[1]]=int(m[2],16)
    return out
B0=syms(0);B2=syms(2)
def cpu(bank):
    c=MPU()
    c.memory[0xf000:0x10000]=ROM[bank*4096:(bank+1)*4096]
    return c
def call(c,addr):
    c.sp=255
    c.stPushWord(0x1ff)
    c.pc=addr
    before=c.processorCycles
    for n in range(12000):
        c.step()
        if c.pc==0x200:return c.processorCycles-before
    raise AssertionError(f'routine {addr:04X} did not return; PC={c.pc:04X}')
def setv(c,table,name,value,offset=0):
    c.memory[table[name]+offset]=value
def get(c,table,name,offset=0):
    return c.memory[table[name]+offset]

capture_cases=[]
for vine,row in ((0,0),(1,9)):
    c=cpu(2)
    y=c.memory[B2['RowTopB2']+row]
    for k,v in (('PlayerX',76),('PlayerY',y),('Captured',0),
                ('EscapeCount',2),('Grace',0),('GirlBlock',0),
                ('Swing',0),('TipCol',8),('TipRow',row),('CutCell',255)):
        setv(c,B2,k,v,vine if k in ('TipCol','TipRow','CutCell') else 0)
    setv(c,B2,'TipRow',255,1-vine)
    setv(c,B2,'CutCell',255,1-vine)
    cycles=call(c,B2['CaptureCheck'])
    assert get(c,B2,'Captured')==vine+1,('capture not recorded',vine)
    assert get(c,B2,'GirlBlock')==15,('first post-capture move not blocked',vine)
    assert get(c,B2,'EscapeCount')==0,('escape counter not reset',vine)
    capture_cases.append({'vine':vine,'row':row,'row_top':y,'cycles':cycles,
                         'GirlBlock':get(c,B2,'GirlBlock')})

def setup_combat(monster):
    c=cpu(0)
    init=(('PlayerX',76),('PlayerY',90),('Direction',15),
          ('AttackDir',1),('Captured',1),('EscapeCount',0),
          ('TipRow',0),('TipCol',8),('Rand',33),('DoorTimer',200),
          ('Tick',3),('HP',5 if monster else 0),('MonsterX',90),
          ('MonsterY',90),('Speed',0),('SpeedAcc',0),('Stun',0),
          ('CutCell',255),('Dead',0))
    for k,v in init:setv(c,B0,k,v)
    setv(c,B0,'HP',0,1)
    setv(c,B0,'DoorTimer',200,1)
    setv(c,B0,'TipRow',255,1)
    setv(c,B0,'CutCell',255,1)
    return c

def frame(c,press):
    c.memory[0x0c]=0 if press else 0x80
    call(c,B0['Combat'])
    return {k:get(c,B0,k) for k in
            ('EscapeCount','Captured','Cooldown','Swing','SwingHit',
             'PreviousFire','HP','CutCell','Grace','Dead')}

# Holding the button through auto-repeat must count as only ONE escape press.
c=setup_combat(False)
for _ in range(40): hold=frame(c,True)
assert hold['EscapeCount']==1 and hold['Captured']==1,hold
# Release then two distinct new presses.
for _ in range(3):frame(c,False)
second=frame(c,True)
assert second['EscapeCount']==2 and second['Captured']==1,second
for _ in range(3):frame(c,False)
third=frame(c,True)
assert third['Captured']==0 and third['EscapeCount']==3,third
assert third['CutCell']==8 and third['Grace']==45,third

# A living monster within axe reach, but not body-contact, must consume
# each fresh swing before EscapeCount is permitted to advance.
m=setup_combat(True)
p=frame(m,True)
assert p['HP']==4 and p['EscapeCount']==0 and p['Captured']==1,p
for target in (3,2):
    for _ in range(20):frame(m,False)
    setv(m,B0,'MonsterX',90)
    setv(m,B0,'MonsterY',90)
    setv(m,B0,'Stun',0)
    p=frame(m,True)
    assert p['HP']==target and p['EscapeCount']==0 and p['Captured']==1, (target,p)
# With a living but distant monster, clean presses must now free the girl.
setv(m,B0,'MonsterX',120)
setv(m,B0,'MonsterY',120)
for target in (1,2,3):
    for _ in range(3):frame(m,False)
    p=frame(m,True)
    assert p['EscapeCount']==target,(target,p)
    if target<3:assert p['Captured']==1,p
    else:assert p['Captured']==0 and p['CutCell']==8,p

print(json.dumps({'status':'PASS','capture_cases':capture_cases,
                   'held_fire_frames':40,
                   'clean_fresh_presses_to_escape':3,
                   'monster_hits_prioritized':3,
                   'monster_left_alive_after_release':get(m,B0,'HP'),
                   'scope':'actual 6502 instructions in py65, bank0 and bank2; not TIA or independent verification'},indent=2))
