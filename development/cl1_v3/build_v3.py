#!/usr/bin/env python3
"""CL1-B v3 source-only recovery; actual B v2 archive is build authority.
Transpose exact position-dependent union into 14 classes / 45 shared
12-context vectors. No fallback or approximation, no persistent RAM.
"""
import pathlib,sys,subprocess,shutil,re,hashlib,json,tarfile,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];I=Path(sys.argv[1]).resolve();E=Path(sys.argv[2]).resolve();E.mkdir(exist_ok=True,parents=True)
base=E/'v2';base.mkdir(exist_ok=True)
with tarfile.open(I/'B/source.tar.gz') as t:t.extractall(base,filter='data')
def build(d,log):
 with log.open('w') as f:subprocess.run(['sh','build.sh'],cwd=d,stdout=f,stderr=subprocess.STDOUT,check=True)
 print(log.read_text(),flush=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def syms(d,bank):return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(d/'build'/f'bank{bank}.sym').read_text(),re.M)}
def replace(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a));return s.replace(a,b)
B=base/'fullgame';build(B,E/'baseline-build1.log');b=(B/'build/TheCabin_NTSC_F6.bin').read_bytes()
assert sha(b)=='5a26b7b0b11e524fd67eece4a8d452445167eded3cf8b784a9dc32e4daad2b52' and b==(I/'B/TheCabin_CL1B.bin').read_bytes()
build(B,E/'baseline-build2.log');assert b==(B/'build/TheCabin_NTSC_F6.bin').read_bytes()
# Oracle generator uses actual approved sprite bytes from exact rebuilt B.
S=syms(B,0)
def rows(n,h,scale,shift,flip):
 a=S['Sprite'+str(n)]-0xf000
 return tuple(sum(((1<<scale)-1)<<(scale*i+shift) for i in range(8) if q&(128>>(7-i if flip else i))) for q in b[a:a+h])
mon=[rows(n,16,2,1,False) for n in (5,6,12)]
girl=[rows(p,12,1,0,f) for p in range(3) for f in (0,1)]
def mask(c,my,dy):
 p,w,f=c//4,c//2%2,c%2;g=girl[2*(1+(p==1) if w else 0)+f];m=mon[p];r=0
 for j in range(12):
  line=my-dy+j;rel=line-my;src=(39 if line in (41,42) else (line-1)//2*2+1)-my
  v=(m[rel] if 0<=rel<16 else 0)|(m[src] if 1<=line<100 and 0<=src<16 else 0)
  for dx in range(-12,3):
   if (v<<dx if dx>=0 else v>>-dx)&g[j]:r|=1<<(dx+12)
 return r
classes=[];ys=[]
for y in range(84):
 rr=tuple(tuple(mask(c,y,d) for c in range(12)) for d in range(-18,12))
 if rr not in classes:classes.append(rr)
 ys.append(classes.index(rr))
vecs=sorted(set(v for cl in classes for v in cl));vi={v:i for i,v in enumerate(vecs)}
masks=sorted(set(v for t in vecs for v in t));mi={v:i for i,v in enumerate(masks)}
assert len(classes)==14 and len(vecs)==45 and len(masks)==31
maps=[[4*vi[v] for v in cl] for cl in classes]
V=[[mi[v[c]] for v in vecs for c in range(p*4,p*4+4)] for p in range(3)]
# Exhaustive generated-data reconstruction against per-pixel source model.
for my,dy,c in itertools.product(range(84),range(-18,12),range(12)):
 assert masks[V[c//4][maps[ys[my]][dy+18]+c%4]]==mask(c,my,dy)
def data(n,values):return n+'\n'+''.join('        byte '+','.join('$%02x'%v for v in values[i:i+16])+'\n' for i in range(0,len(values),16))
asm=r'''
; Exact B v3. Candidate = shared phase/walk/facing context. Ptr+1 = slot.
; Tmp/Tmp2 = normalized dx and dy+18. No other scratch or persistent writes.
CLService
        lda Tick
        and #24
        lsr
        cmp #12
        bne CLBPhase
        lda #4
CLBPhase
        ldy Walk
        beq CLBIdle
        ora #2
CLBIdle
        sta Candidate
        lda Facing
        lsr
        lsr
        lsr
        ora Candidate
        sta Candidate
        ldx #1
CLBodyLoop
        lda HP,x
        beq CLBodyNext
        lda MonsterX,x
        sec
        sbc GirlX
        clc
        adc #12
        cmp #15
        bcs CLBodyNext
        sta Tmp
        lda MonsterY,x
        sec
        sbc GirlY
        clc
        adc #18
        cmp #30
        bcs CLBodyNext
        sta Tmp2
        lda Candidate
        ldy ChaseDir,x
        cpy #1
        bne CLNoReflect
        eor #1
        sta Ptr
        lda #14
        sec
        sbc Tmp
        sta Tmp
        jmp CLBRun
CLNoReflect
        sta Ptr
CLBRun
        stx Ptr+1
        ldy MonsterY,x
        jmp CLCheck
CLBodyNext
        dex
        bpl CLBodyLoop
        clc
        jmp ToGameReturn
CLBReturnHit
        ldx Ptr+1
        sec
        jmp ToGameReturn
CLCheck
        ldx CLClassY,y
        lda CLClassOff,x
        clc
        adc Tmp2
        cpx #8
        bcs CLMapHigh
        tax
        lda CLMap0,x
        jmp CLVector
CLMapHigh
        tax
        lda CLMap1,x
CLVector
        clc
        adc Ptr
        tay
        ldx Ptr
        cpx #4
        bcc CLPose0
        cpx #8
        bcc CLPose1
        lda CLVec2-8,y
        jmp CLMask
CLPose1
        lda CLVec1-4,y
        jmp CLMask
CLPose0
        lda CLVec0,y
CLMask
        tax
        ldy Tmp
        cpy #8
        bcs CLHigh
        lda CLDictLo,x
        bcc CLTest
CLHigh
        lda CLDictHi,x
CLTest
        and CLBitMask,y
        bne CLBReturnHit
        ldx Ptr+1
        jmp CLBodyNext
'''
asm+=data('CLClassY',ys)+data('CLClassOff',[(i%8)*30 for i in range(14)])+data('CLMap0',[v for row in maps[:8] for v in row])+data('CLMap1',[v for row in maps[8:] for v in row])
for p in range(3):asm+=data('CLVec'+str(p),V[p])
asm+=data('CLDictLo',[v&255 for v in masks])+data('CLDictHi',[v>>8 for v in masks])+data('CLBitMask',[1<<(d&7) for d in range(15)])
dst=E/'B/fullgame';shutil.copytree(B,dst,ignore=shutil.ignore_patterns('build'),dirs_exist_ok=True)
(dst/'collision_lab.inc').write_text(asm)
# Preserve row-major and lower-owner-first selection. Keep the row in Y;
# use X for table index and replace two-sided CMP/branch with equivalent
# unsigned interval test. Keep QY output; X/Y/A on miss are caller-clobbered.
logic=(dst/'logic.inc').read_text()
a=logic.index('\nRectRow\n');z=logic.index('\nCutService\n',a)
rect=r'''
RectRow
        sty QY
        lda Length+1
        beq RectUpper
        tya
        clc
        adc Base+1
        cmp Limit+1
        bcc RectUpper
        beq RectLowerPartial
        tax
        lda FullRows,x
        jmp RectLowerCode
RectLowerPartial
        lda Partial+1
RectLowerCode
        beq RectUpper
        tax
        lda RectHi
        cmp SpanLo,x
        bcc RectUpper
        lda SpanHi,x
        cmp RectLo
        bcc RectUpper
        ldx #1
        jmp RectHit
RectUpper
        lda Length
        beq RectNextRow
        tya
        clc
        adc Base
        cmp Limit
        beq RectUpperPartial
        bcs RectNextRow
        tax
        lda FullRows,x
        jmp RectUpperCode
RectUpperPartial
        lda Partial
RectUpperCode
        beq RectNextRow
        tax
        lda RectHi
        cmp SpanLo,x
        bcc RectNextRow
        lda SpanHi,x
        cmp RectLo
        bcc RectNextRow
        ldx #0
RectHit
        stx HitOwner
        sec
        jmp ToGameReturn
RectNextRow
        cpy RectBottom
        beq RectMiss
        iny
        jmp RectRow
RectMiss
        clc
        jmp ToGameReturn
        ; preserve all following addresses, including growth/renderer tables.
        ds $F0D8-*,$EA
'''
logic=logic[:a]+rect+logic[z:];(dst/'logic.inc').write_text(logic)
game=(dst/'game.inc').read_text()
game=replace(game,'        jsr DoorTouch\n        jsr Contact','        jsr CLDoorFast\n        jsr Contact')
game+=r'''
; Both doors have |dx|<3. At x=3..93 no door may close.
; Outside that exact interval enter the original untouched routine.
CLDoorFast
        lda GirlX
        cmp #3
        bcc CLDoorSlow
        cmp #94
        bcs CLDoorSlow
        rts
CLDoorSlow
        jmp DoorTouch
'''
# V3 second iteration: preserve original renderer's AxeRect/AxeRectX and
# original public CLAxeGroup. Fire alone uses the equivalent preparation
# entry; retain exact unclipped origin through clipping, then skip duplicate work.
game=replace(game,'        jsr AxeRect\n        lda RectX','        jsr CLAttackRect\n        lda RectX')
game=replace(game,'        jsr CLAxeGroup\n        bcc AttackNoMonster','        jsr CLAxePrepared\n        bcc AttackNoMonster')
game=replace(game,'        sta Tmp2\n        lda Tick\n        and #24','        sta Tmp2\nCLAxePrepared\n        lda Tick\n        and #24')
game+=r'''
; Same AxeRect outputs, but common fully-in-bounds case first.
; Tmp/Tmp2 retain unclipped origin until CLAxePrepared; existing scratch.
CLAttackRect
        ldx Aim
        lda #7
        sta RectW
        sta RectH
        lda GirlX
        clc
        adc AxeDX,x
        sta Tmp
        cmp #97
        bcc CLAXOK
        cmp #248
        bcs CLAXNeg
        cmp #104
        bcs CLAEmpty
        pha
        eor #255
        clc
        adc #104
        sta RectW
        pla
        jmp CLAXOK
CLAXNeg
        clc
        adc #8
        beq CLAEmpty
        sec
        sbc #1
        sta RectW
        lda #0
CLAXOK
        sta RectX
        lda GirlY
        clc
        adc AxeDY,x
        sta Tmp2
        cmp #93
        bcc CLAYOK
        cmp #248
        bcs CLAYNeg
        cmp #100
        bcs CLAEmpty
        pha
        eor #255
        clc
        adc #100
        sta RectH
        pla
        jmp CLAYOK
CLAYNeg
        clc
        adc #8
        beq CLAEmpty
        sec
        sbc #1
        sta RectH
        lda #0
CLAYOK
        sta RectY
        rts
CLAEmpty
        lda #255
        sta RectX
        sta RectY
        rts
'''
(dst/'game.inc').write_text(game)
build(dst,E/'B/build1.log');v=(dst/'build/TheCabin_NTSC_F6.bin').read_bytes()
build(dst,E/'B/build2.log');assert v==(dst/'build/TheCabin_NTSC_F6.bin').read_bytes() and len(v)==16384
# All renderer banks, timer windows, existing bank3 sound/art/scheduling
# and bank1 logic/growth unchanged except explicitly enumerated areas.
assert v[:4096]==b[:4096] and v[8192:12288]==b[8192:12288]
s1=syms(B,1);s3=syms(B,3);q1=syms(dst,1);q3=syms(dst,3)
for k in ('CutService','LogicEnd','FullRows','SpanLo','SpanHi'):assert s1[k]==q1[k],k
for k in ('Game','DoorTouch','Contact','FireSampled','UpdateSound','SelectRender','MonsterGait','CLAxeGroup','WaitOver'):assert s3[k]==q3[k],k
changes=[i for i,(a,z) in enumerate(zip(b,v)) if a!=z]
allowed=lambda i: (4096+s1['RectService']-0xf000<=i<4096+s1['CutService']-0xf000) or (4096+s1['CLService']-0xf000<=i<4096+0xf70) or (12288<=i<12288+s3['InitGame']-0xf000) or (12288+s3['Attack']-0xf000<=i<12288+s3['AttackNoMonster']-0xf000) or (12288+q3['CLDoorFast']-0xf000<=i<12288+0xf70)
assert all(allowed(i) for i in changes),[hex(i) for i in changes if not allowed(i)]
assert v[4096+s1['CutService']-0xf000:4096+s1['LogicEnd']-0xf000]==b[4096+s1['CutService']-0xf000:4096+s1['LogicEnd']-0xf000]
(E/'B/TheCabin_CL1B.bin').write_bytes(v)
with tarfile.open(E/'B/source.tar.gz','w:gz') as t:
 for p in dst.iterdir():
  if p.name!='build':t.add(p,arcname='fullgame/'+p.name)
meta={'baseline_sha256':sha(b),'candidate_sha256':sha(v),'bytes':len(v),'classes':len(classes),'vectors':len(vecs),'masks':len(masks),'model_reconstruction_cases':84*30*12,'changed_bytes':len(changes),'renderer_banks_exact':True,'bank1_logic_after_rect_exact':True,'bank3_game_audio_axe_render_labels_unchanged':True,'new_scratch':0,'shared_attack_origin':True}
(E/'B/build.json').write_text(json.dumps(meta,indent=2));print('V3_BUILD',json.dumps(meta),flush=True)
