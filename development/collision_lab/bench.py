#!/usr/bin/env python3
"""CL1 isolated real F6 overlay bench. No live callsites changed. NMOS 6502.
Input ABI: $A2 dx (normalized signed byte), $A3 dy, $A4 context, $A5 monster Y.
Context 0..11: pose*4+walking*2+relative girl reflection; 12..14: logical 8x8 axe.
Return C, clobber A/X/Y and A2..A6. Actor-slot normalization is NOT integrated.
"""
from pathlib import Path
import sys, re, hashlib, subprocess, json, itertools, collections, functools, time
from py65.devices.mpu6502 import MPU
BUILD=Path(sys.argv[1]); OUT=Path(sys.argv[2]);OUT.mkdir(exist_ok=True,parents=True)
base=(BUILD/'TheCabin_NTSC_F6.bin').read_bytes()
assert len(base)==16384 and hashlib.sha256(base).hexdigest()=="87e3e2b07010f8c145726e1a0f35a86c1995d672ce2c7a08a592e6af0a7b049e"
def syms(p):
    return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',p.read_text(),re.M)}
S=syms(BUILD/'bank0.sym'); G=syms(BUILD/'bank3.sym')
def pixels(n,h,scale,shift,flip):
    q=S['Sprite'+str(n)]-0xf000
    return tuple(sum(((1<<scale)-1)<<(scale*i+shift) for i in range(8) if b&(128>>(7-i if flip else i))) for b in base[q:q+h])
mon=[pixels(n,16,2,1,False) for n in (5,6,12)]
girl=[pixels(p,12,1,0,f) for p in range(3) for f in (0,1)]
ctx=[(p,2*(1+(p==1) if w else 0)+f,12) for p,w,f in itertools.product(range(3),range(2),range(2))]+[(p,-1,8) for p in range(3)]
def girlrows(c):
    return girl[ctx[c][1]] if c<12 else (255,)*8
def sh(m,dx):return m<<dx if dx>=0 else m>>(-dx)
# generator: shift masks and compare rows
def ideal(c,dy):
    p,_,h=ctx[c];g=girlrows(c)
    return sum(1<<(dx+12) for dx in range(-12,3) if any(sh(mon[p][j],dx)&g[j+dy] for j in range(16) if 0<=j+dy<h))
I=[{dy:ideal(c,dy) for dy in range(-15,ctx[c][2])} for c in range(15)]
# Separate oracle: horizontal bitset from *pairs* of occupied pixels, not shift test.
@functools.lru_cache(None)
def pairmask(m,g):
    v=0
    for a in range(17):
        if not m>>a&1:continue
        for b in range(8):
            if g>>b&1 and -12<=b-a<=2:v|=1<<(b-a+12)
    return v
def oracle(c,my,dy):
    p,_,h=ctx[c];g=girlrows(c);i=r=0
    for j in range(h):
        line=my-dy+j;rel=line-my
        if 0<=rel<16:i|=pairmask(mon[p][rel],g[j])
        src=39 if line in (41,42) else (line-1)//2*2+1
        if 1<=line<100 and 0<=src-my<16:r|=pairmask(mon[p][src-my],g[j])
    return i,r
# Removal exceptions: normal even-Y raster shift replaces row41/42.
# All other Y are independently tested below, not assumed equivalent.
rd=[];rl=[];rh=[];offsets=[]
for my in (26,34):
    for c in range(15):
        offsets.append(len(rd))
        for dy in range(-18,ctx[c][2]):
            i,r=oracle(c,my,dy)
            norm=I[c].get(dy,0)|I[c].get(dy+1,0)
            bad=norm&~(i|r)
            if bad:rd.append(dy&255);rl.append(bad&255);rh.append(bad>>8)
offsets.append(len(rd))
assert len(rd)<256
vals=[I[c][d] for c in range(15) for d in range(-15,ctx[c][2])]
assert len(vals)==393
groups=[vals[:162],vals[162:324],vals[324:]]
dictionary=sorted(set(vals))
off=[(c%6)*27 if c<12 else (c-12)*23 for c in range(15)]
gbase=[max(0,g)*13 for p,g,h in ctx];pbase=[p*8 for p,g,h in ctx]
gUnion=[]
for g in girl:
    gUnion.extend([(g[41-(42-k)] if 0<=41-(42-k)<12 else 0)|(g[k] if k<12 else 0) for k in range(13)])
# monster silhouette fits exactly x 5..12, rows repeat in pairs
assert all(m%32==0 and m>>5<256 for p in mon for m in p)
assert all(p[::2]==p[1::2] for p in mon)
mrows=[v>>5 for p in mon for v in p[::2]]
unique=sorted(set(mrows));projected=[sh(v,d-7)&255 for v in unique for d in range(15)]
def bytearray_asm(label,a):
    return label+'\n'+''.join('        byte '+','.join('$%02x'%v for v in a[i:i+16])+'\n' for i in range(0,len(a),16))
def build_variant(name,direct,projection,core_only,align):
    src=['        processor 6502\n        org $F9C3\nDX = $A2\nDY = $A3\nCTX = $A4\nMY = $A5\nTMP = $A6\n']
    # Entire bank-switch service and fast path: input raw modular delta.
    src.append('''LabIdeal
        jsr Broad
        bcc ReturnMiss
        lda DY
        jsr Ideal
        jmp $FFC0
LabFull
        jsr Broad
        bcc ReturnMiss
        lda DY
        jsr Ideal
        bcs ReturnHit
''')
    if core_only:
        src.append('        jmp ReturnMiss\n')
    else:
        src.append('''        lda MY
        and #1
        bne Hinge
        lda DY
        clc
        adc #1
        jsr Ideal
        bcc Hinge
        lda MY
        cmp #26
        beq RemoveLow
        cmp #34
        bne ReturnHit
        lda CTX
        clc
        adc #15
        bne Remove
RemoveLow
        lda CTX
Remove
        tax
        ldy RStart,x
        lda RStart+1,x
        sta TMP
RLoop
        cpy TMP
        beq ReturnHit
        lda Rdy,y
        cmp DY
        beq RCheck
        iny
        bne RLoop
RCheck
        ldx DX
        cpx #8
        bcs RHigh
        lda RLo,y
        bcc RTest
RHigh
        lda RHi,y
RTest
        and BitMasks,x
        beq ReturnHit
        bne ReturnMiss
Hinge
        lda MY
        sec
        sbc #24
        cmp #16
        bcs ReturnMiss
        eor #15
        lsr
        ldx CTX
        clc
        adc PoseBase,x
        tax
        lda MRow,x
        sta TMP
        lda MY
        sec
        sbc DY
        eor #255
        clc
        adc #43
        ldx CTX
        cpx #12
        bcs HAxe
        cmp #13
        bcs ReturnMiss
        clc
        adc GirlBase,x
        tay
        lda GUnion,y
        jmp HProject
HAxe
        cmp #9
        bcs ReturnMiss
        lda #255
HProject
        sta DY
''')
        if projection:
            src.append('''        lda TMP
        clc
        adc DX
        tax
        lda Projected,x
        and DY
        cmp #1
        jmp $FFC0
''')
        else:
            src.append('''        ldy DX
        lda ShiftLo,y
        sta CTX
        lda ShiftHi,y
        sta MY
        lda TMP
        jmp (CTX)
''')
            for n in range(7,0,-1):src.append(f'SR{n}\n        lsr\n')
            src.append('        jmp HCompare\n')
            for n in range(7,0,-1):src.append(f'SL{n}\n        asl\n')
            src.append('HCompare\n        and DY\n        cmp #1\n        jmp $FFC0\n')
    src.append('''ReturnHit
        sec
        jmp $FFC0
ReturnMiss
        clc
        jmp $FFC0
Broad
        lda DX
        clc
        adc #12
        cmp #15
        bcs BroadMiss
        sta DX
        lda DY
        clc
        adc #18
        ldx CTX
        cpx #12
        bcs BroadAxe
        cmp #30
        rts
BroadAxe
        cmp #26
        rts
BroadMiss
        sec
        rts
''')
    # CMP returns carry SET for outside; invert at callsite or implement range polarity.
    # Both return paths below are explicit, avoid complementing C with a RMW trick.
    src[-1]=src[-1].replace('        cmp #30\n        rts','        cmp #30\n        bcs BroadMiss\n        sec\n        rts').replace('        cmp #26\n        rts','        cmp #26\n        bcs BroadMiss\n        sec\n        rts').replace('\nBroadMiss\n        sec','\nBroadMiss\n        clc')
    # Modular broad phase includes the two extended hinge rows.
    src.append('''Ideal
        clc
        adc #15
        cmp #27
        bcs IMiss
        ldx CTX
        cpx #12
        bcs IAxe
        cpx #6
        bcs IBody1
        clc
        adc Offset,x
        tax
        ldy DX
        jmp Lookup0
IBody1
        clc
        adc Offset,x
        tax
        ldy DX
        jmp Lookup1
IAxe
        cmp #23
        bcs IMiss
        clc
        adc Offset,x
        tax
        ldy DX
        jmp Lookup2
IMiss
        clc
        rts
''')
    # Keep branches to far ReturnMiss/Hit in range (all such branches become short
    # inverse branch + absolute jump; local branches remain relative).
    # All low/high lookups are actual assembled table reads.
    for j in range(3):
        src.append(f'Lookup{j}\n')
        if not direct:
            src.append(f'        lda Idx{j},x\n        tax\n        jmp CommonLookup\n')
        else:
            src.append(f'''        cpy #8
        bcs High{j}
        lda L{j},x
        and BitMasks,y
        cmp #1
        rts
High{j}
        lda H{j},x
        and BitMasks,y
        cmp #1
        rts
''')
    if not direct:
        src.append('''CommonLookup
        cpy #8
        bcs CommonHigh
        lda DictLo,x
        and BitMasks,y
        cmp #1
        rts
CommonHigh
        lda DictHi,x
        and BitMasks,y
        cmp #1
        rts
''')
    asm=''.join(src)
    # Use nearby branches for main fast path if possible; long-branch expansion
    # is intentionally measured in this first diagnostic implementation.
    lines=[];n=0
    for l in asm.splitlines():
        p=re.fullmatch(r'\s*(bcc|bcs|beq|bne) (ReturnMiss|ReturnHit|Hinge)',l)
        if p:
            opp={'bcc':'bcs','bcs':'bcc','beq':'bne','bne':'beq'}[p[1]]
            lines += [f'        {opp} LB{n}',f'        jmp {p[2]}',f'LB{n}'];n+=1
        else:lines.append(l)
    asm='\n'.join(lines)+'\n'
    if not core_only:
        asm+=bytearray_asm('RStart',offsets)+bytearray_asm('Rdy',rd)+bytearray_asm('RLo',rl)+bytearray_asm('RHi',rh)
        asm+=bytearray_asm('PoseBase',pbase)+bytearray_asm('GirlBase',gbase)+bytearray_asm('GUnion',gUnion)
        asm+=bytearray_asm('MRow',[unique.index(v)*15 for v in mrows] if projection else mrows)
        if projection:asm+=bytearray_asm('Projected',projected)
        else:
            labels=['SR'+str(7-i) if i<7 else 'HCompare' if i==7 else 'SL'+str(i-7) for i in range(15)]
            asm+='ShiftLo\n        byte '+','.join('<'+x for x in labels)+'\nShiftHi\n        byte '+','.join('>'+x for x in labels)+'\n'
    asm+=bytearray_asm('Offset',off)+bytearray_asm('BitMasks',[1<<(d&7) for d in range(15)])
    if direct:
        if align:
            for j,k in [(0,'L'),(0,'H'),(1,'L'),(1,'H')]:
                asm+='        align 256\n'+bytearray_asm(k+str(j),[(v&255 if k=='L' else v>>8) for v in groups[j]])
                if j==0:asm+=bytearray_asm(k+'2',[(v&255 if k=='L' else v>>8) for v in groups[2]])
        else:
            for j,a in enumerate(groups):asm+=bytearray_asm('L'+str(j),[v&255 for v in a])+bytearray_asm('H'+str(j),[v>>8 for v in a])
    else:
        for j,a in enumerate(groups):
            if align:asm+='        align 256\n'
            asm+=bytearray_asm('Idx'+str(j),[dictionary.index(v) for v in a])
        asm+=bytearray_asm('DictLo',[v&255 for v in dictionary])+bytearray_asm('DictHi',[v>>8 for v in dictionary])
    asm+='LabEnd\n        if * > $FF70\n        err\n        endif\n'
    d=OUT/name;d.mkdir(exist_ok=True)
    (d/'overlay.asm').write_text(asm)
    p=subprocess.run(['dasm','overlay.asm','-f3','-ooverlay.bin','-loverlay.lst','-soverlay.sym'],cwd=d,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (d/'assemble.log').write_text(p.stdout)
    if p.returncode:return {'name':name,'assembly':'FAIL','log':p.stdout[-3000:]}
    sym=syms(d/'overlay.sym')
    assert len((d/'overlay.bin').read_bytes())==sym['LabEnd']-0xf9c3
    rom=bytearray(base)
    ov=(d/'overlay.bin').read_bytes()
    rom[4096+0x9c3:4096+0x9c3+len(ov)]=ov
    # F6 bank stubs in verified free space. Existing return stub untouched.
    for bank in range(4):
        for addr,label in [(0xff70,'LabFull'),(0xff78,'LabIdeal')]:
            target=sym[label]
            pos=bank*4096+addr-0xf000
            rom[pos:pos+6]=bytes([0xad,0xf7,0xff,0x4c,target&255,target>>8])
    assert len(rom)==16384
    # protect every non-overlay byte including actual approved art and kernel
    for pos,(a,b) in enumerate(zip(base,rom)):
        if a!=b:assert (0x19c3<=pos<0x19c3+len(ov)) or 0xf70<=pos%4096<0xf7e
    (d/'lab.bin').write_bytes(rom)
    return {'name':name,'assembly':'PASS','used_bank1':len(ov)+16,'overlay_bytes':len(ov),'bank1_free_before_stub':0xff70-sym['LabEnd'],'sha256':hashlib.sha256(rom).hexdigest(),'direct':direct,'projected':projection,'core_only':core_only,'aligned':align}
class F6:
    def __init__(self,rom):
        self.rom=rom;self.ram=bytearray(65536);self.bank=3;self.switches=0;self.writes=set()
    def __getitem__(self,a):
        a&=65535
        if a>=0xf000:
            if 0xfff6<=a<=0xfff9:
                self.bank=a-0xfff6;self.switches+=1
            return self.rom[self.bank*4096+(a&4095)]
        if 0x180<=a<=0x1ff:a-=256
        return self.ram[a]
    def __setitem__(self,a,v):
        a&=65535
        if 0x180<=a<=0x1ff:a-=256
        assert a<0xf000
        self.ram[a]=v&255;self.writes.add(a)
def call(cpu,mem,addr,bank=3):
    cpu.pc=addr;cpu.sp=0xfd;cpu.p=0x20;cpu.a=cpu.x=cpu.y=0
    mem.ram[0xfe]=255;mem.ram[0xff]=0xef;mem.bank=bank;mem.switches=0;mem.writes.clear()
    start=cpu.processorCycles;sp=cpu.sp
    n=0
    while cpu.pc!=0xf000:
        cpu.step();sp=min(sp,cpu.sp);n+=1
        if n>1000:raise RuntimeError(('runaway',hex(addr),hex(cpu.pc)))
    assert cpu.sp==0xff
    return bool(cpu.p&1),cpu.processorCycles-start+6,0xff-sp
# Independent ideal and conservative union oracle for entire normalized
# broad-phase geometry. Test all legal target Y; includes out-of-floor unclipped
# axe origin; clip equivalence is separately verified against original AxeRect.
cases=[];counts=collections.Counter()
for c in range(15):
    h=ctx[c][2]
    for my in range(84):
        for dy in range(-18,h):
            ty=my-dy
            if not (0<=ty<=88 if c<12 else -8<=ty<=100):continue
            i,r=oracle(c,my,dy)
            assert i==I[c].get(dy,0),(c,my,dy)
            for dx in range(-12,3):
                bit=1<<(dx+12);old=(-15<=dy<h)
                a=bool(i&bit);b=bool((i|r)&bit)
                counts['cases']+=1
                counts['old_envelope']+=old
                counts['old_without_raster']+=old and not bool(r&bit)
                counts['old_missed_raster']+=(not old) and bool(r&bit)
                counts['union_without_raster']+=b and not bool(r&bit)
                counts['union_outside_old']+=b and not old
                cases.append((c,my,dy,dx,a,b))
# Frozen actual AxeRect edge clipping: all legal girl positions and 8 aims.
m=F6(base);cpu=MPU(memory=m);clip=collections.Counter()
DXs=(8,-8,0,0,6,6,-6,-6);DYs=(2,2,12,-8,10,-6,10,-6)
for gx,gy,aim in itertools.product(range(97),range(89),range(8)):
    m.ram[0x8c]=gx;m.ram[0x8d]=gy;m.ram[0x97]=aim
    call(cpu,m,G['AxeRect'])
    x,y=gx+DXs[aim],gy+DYs[aim];x0,y0=max(0,x),max(0,y);x1,y1=min(103,x+7),min(99,y+7)
    if x0>x1 or y0>y1:
        assert m.ram[0xe7]==255 and m.ram[0xe8]==255,(gx,gy,aim)
        clip['empty']+=1
    else:
        assert tuple(m.ram[0xe7:0xeb])==(x0,y0,x1-x0,y1-y0),(gx,gy,aim,tuple(m.ram[0xe7:0xeb]),(x0,y0,x1-x0,y1-y0))
        clip['partial']+=x1-x0!=7 or y1-y0!=7
    clip['total']+=1
# Clipping cannot remove any possible monster pixel from the intersection:
# opaque x in [5,100], ideal Y [0,98], actual Y [1,99].
assert all(5<=a<=12 for p in mon for row in p for a in range(17) if row>>a&1)
assert all(0<=my+j<=98 for my in range(84) for j in range(16))
summary={'baseline_sha256':hashlib.sha256(base).hexdigest(),'model_counts_normalized':dict(counts),'axe_clip_native_cpu':dict(clip),'ideal_masks':len(vals),'unique_masks':len(dictionary),'direct_data':len(vals)*2,'dictionary_data':len(vals)+2*len(dictionary),'removal_records':len(rd),'variants':[]}
print('MODEL',json.dumps(summary),flush=True)
(OUT/'summary.json').write_text(json.dumps(summary,indent=2))
variants=[('direct-core-aligned',True,False,True,True),('direct-core-packed',True,False,True,False),('compact-core-aligned',False,False,True,True),('compact-core-packed',False,False,True,False),('compact-full-projected',False,True,False,False),('compact-full-shift',False,False,False,False),('direct-full-projected',True,True,False,False),('direct-full-shift',True,False,False,False)]
for spec in variants:
    res=build_variant(*spec);summary['variants'].append(res)
    print('ASSEMBLED',json.dumps(res),flush=True)
    if res['assembly']!='PASS':
        (OUT/'summary.json').write_text(json.dumps(summary,indent=2));continue
    name=res['name'];rom=(OUT/name/'lab.bin').read_bytes()
    m=F6(rom);cpu=MPU(memory=m);cy=collections.Counter();maxima={};stack=0;tests=0;bad=0;examples=[]
    # Core cases exhaustive across contexts/deltas; full across Y as well.
    seq=cases if not res['core_only'] else [(c,0,dy,dx,bool(I[c].get(dy,0)&(1<<(dx+12))),False) for c in range(15) for dy in range(-18,ctx[c][2]) for dx in range(-12,3)]
    def test(c,my,dy,dx,want,addr,kind):
        nonlocal_dummy=0
        m.ram[0xa2:0xa6]=bytes((dx&255,dy&255,c,my))
        got,cost,s=call(cpu,m,addr)
        assert m.bank==3 and m.switches==2
        assert all(0xa2<=a<=0xa6 or 0xf5<=a<=0xff for a in m.writes),m.writes
        key=kind+('-body' if c<12 else '-axe')
        return got,cost,s,key
    for c,my,dy,dx,a,b in seq:
        want,addr,kind=(a,0xff78,'ideal') if res['core_only'] else (b,0xff70,'union')
        got,cost,s,key=test(c,my,dy,dx,want,addr,kind)
        tests+=1;stack=max(stack,s);cy[key]+=cost
        if key not in maxima or cost>maxima[key]['cycles']:maxima[key]={'cycles':cost,'ctx':c,'my':my,'dy':dy,'dx':dx,'hit':want}
        kh=key+('-hit' if want else '-miss')
        if kh not in maxima or cost>maxima[kh]['cycles']:maxima[kh]={'cycles':cost,'ctx':c,'my':my,'dy':dy,'dx':dx,'hit':want}
        if got!=want:
            bad+=1
            if len(examples)<10:examples.append([c,my,dy,dx,want,got])
    # exhaustive modular broadphase outside interval for all 256x256 pairs
    # (one body and one axe context); full geometry covered above.
    for c in (0,12):
        h=ctx[c][2]
        for dx in range(-128,128):
            for dy in range(-128,128):
                if -12<=dx<=2 and -18<=dy<h:continue
                got,cost,s,key=test(c,40,dy,dx,False,0xff70,'broad')
                tests+=1;stack=max(stack,s)
                if key not in maxima or cost>maxima[key]['cycles']:maxima[key]={'cycles':cost,'ctx':c,'my':40,'dy':dy,'dx':dx,'hit':False}
                if got:
                    bad+=1
                    if len(examples)<10:examples.append([c,40,dy,dx,False,got])
    res.update(tests=tests,mismatches=bad,examples=examples,worst_cycles_including_external_JSR=maxima,max_stack_bytes=stack,result='PASS' if bad==0 else 'FAIL')
    print('RESULT',json.dumps(res),flush=True)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    # No self-approval: diagnostic-only service, not called from live gameplay.
print('DONE',json.dumps(summary),flush=True)
assert any(v.get('result')=='PASS' and not v['core_only'] for v in summary['variants']), 'No passing full diagnostic variant'
assert any(v.get('result')=='PASS' and v['core_only'] and v['direct'] for v in summary['variants'])
assert any(v.get('result')=='PASS' and v['core_only'] and not v['direct'] for v in summary['variants'])
