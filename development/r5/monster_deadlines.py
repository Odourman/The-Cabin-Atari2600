"""Compare exact assembled render register values and cycle deadlines on matched states."""
from pathlib import Path
import json,sys,collections,hashlib
p=Path(__file__).parents[1]/'render-repair'/'phase.py'
ns={'__file__':str(p.resolve())}
exec(p.read_text().split('"""Whole CPU phase execution')[0],ns)
M,S,rom,MPU=ns['Mem'],ns['S'],ns['rom'],ns['MPU']
base=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(base).hexdigest()=='f0f695f60161c847aa8cb9a8302dac58acb2918aac6d5ac1c481bda65d208ed5'
candidate=rom[:];frozen=[base[i:i+4096] for i in range(0,16384,4096)]
class TraceMem(M):
    def __init__(self):super().__init__();self.writes=[]
    def __setitem__(self,a,v):
        if 0<=a<=0x2c or a==0x296:self.writes.append((a,v))
        super().__setitem__(a,v)
def run(d,i,k,pose):
    m=TraceMem();m.phase('Game',3,'WaitOver',3)
    t=ns['j']['thresholds'][i*8+k-8];na=max(range(len(t)),key=lambda a:a+t[a]);nb=t[na]
    ns['setvine'](m,0,i,na);ns['setvine'](m,1,k,nb)
    m.set('DoorOpen',d&1);m.set('DoorOpen',d>>1,1)
    m.set('GirlX',48);m.set('GirlY',40 if i%2 else 56)
    m.set('HP',4,0);m.set('HP',5,1);m.set('MonsterX',2,0);m.set('MonsterX',94,1)
    m.set('MonsterY',29,0);m.set('MonsterY',44,1);m.set('Swing',6 if k%2 else 0);m.set('SwingAim',i)
    m.set('MonDir',k);m.set('Tick',i*16+8*pose+(k%8))
    m.set('ChaseDir',d&1,0);m.set('ChaseDir',d>>1,1)
    m.writes=[];m.bank=0;c=MPU(memory=m,pc=S[0]['Frame']);c.sp=255
    timer=None;out=[];trace=[]
    while c.pc!=S[m.bank]['ToGame']:
        if m.bank==0 and c.pc==S[0]['WaitBlank']:
            assert timer is not None
            c.processorCycles=max(c.processorCycles,timer+43*64);m.m[0x285]=128
        pc=c.pc;bank=m.bank;m.writes=[];c.step()
        trace.append((bank,pc,c.processorCycles))
        for a,v in m.writes:
            out.append((c.processorCycles,a,v))
            if a==0x296:timer=c.processorCycles
        if any(a==2 for a,v in m.writes):c.processorCycles+=(-c.processorCycles)%76
        assert c.processorCycles<24000
    return trace,out
counts=collections.Counter()
for d in range(4):
    for i in range(8):
        for k in range(8,16):
            for pose in (0,1):
                rom[:]=frozen;ta,a=run(d,i,k,pose)
                rom[:]=candidate;tb,b=run(d,i,k,pose)
                assert ta==tb and len(a)==len(b),(d,i,k,pose)
                for x,y in zip(a,b):
                    assert x[:2]==y[:2]
                    if x!=y:
                        # WSYNC is an address-triggered TIA strobe; written data has no effect.
                        # Address, instruction trace, and cycle are still required identical.
                        assert x[1] in (2,28),(d,i,k,pose,x,y)
                        counts['changed_grp1_values' if x[1]==28 else 'changed_ignored_wsync_values']+=1
                    if x[1] in (8,13,14,15,28,12,7):counts['matched_graphics_deadlines']+=1
                counts['matched_render_fixtures']+=1
                counts['matched_instruction_steps']+=len(ta)
rom[:]=candidate
assert counts['changed_grp1_values']>0
out=dict(counts);Path('monster-deadlines.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
