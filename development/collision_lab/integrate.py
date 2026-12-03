#!/usr/bin/env python3
"""Source-built CL1-A restricted ideal, B exact conservative raster union, C three-class union.
Uses approved bench oracle/data generation only; does not repeat diagnostic campaign.
Scratch A2..A6; no permanent RAM. Live wrappers keep slot X on stack.
"""
import sys, pathlib, shutil, subprocess, hashlib, json, itertools, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; BASE=ROOT/'fullgame'; OUT=Path(sys.argv[1]).resolve();OUT.mkdir(parents=True,exist_ok=True)
sys.argv=[str(ROOT/'development/collision_lab/bench.py'),str(BASE/'build'),str(OUT/'generator')]
# Reuse tested Z7 ROM extraction / independent pixel-pair oracle and correction data.
ns={'__name__':'cl1_data'}
exec((ROOT/'development/collision_lab/bench.py').read_text().split('def build_variant(')[0],ns)
ctx=ns['ctx']; I=ns['I']; oracle=ns['oracle']; mon=ns['mon'];girl=ns['girl'];ba=ns['bytearray_asm']
def asmbytes(n,a):return ba(n,a)
def replace_once(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a));return s.replace(a,b)
# ASM routines in bank3, before the original result data. No order changes.
wrappers=r'''
; collision lab: input X = live actor, C = hit. Scratch only A2..A6.
CLBody
        lda MonsterX,x
        sec
        sbc GirlX
        clc
        adc #12
        cmp #15
        bcs CLReject
        sta Tmp
        lda MonsterY,x
        sec
        sbc GirlY
        sta Tmp2
        clc
        adc #CL_YBIAS
        cmp #CL_BODY_RANGE
        bcs CLReject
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
        sta Ptr
        lda Facing
        lsr
        lsr
        lsr
        ora Ptr
        sta Ptr
        lda ChaseDir,x
        cmp #1
        bne CLRun
        lda Ptr
        eor #1
        sta Ptr
        jmp CLReflect
CLReject
        clc
        rts
CLAxe
        ldy Aim
        lda GirlX
        clc
        adc AxeDX,y
        sta Tmp
        lda MonsterX,x
        sec
        sbc Tmp
        clc
        adc #12
        cmp #15
        bcs CLReject
        sta Tmp
        lda GirlY
        clc
        adc AxeDY,y
        sta Tmp2
        lda MonsterY,x
        sec
        sbc Tmp2
        sta Tmp2
        clc
        adc #CL_YBIAS
        cmp #CL_AXE_RANGE
        bcs CLReject
        lda Tick
        and #24
        lsr
        lsr
        lsr
        tay
        lda CLAxePhase,y
        sta Ptr
        lda ChaseDir,x
        cmp #1
        bne CLRun
CLReflect
        lda #14
        sec
        sbc Tmp
        sta Tmp
CLRun
        lda MonsterY,x
        sta Ptr+1
        txa
        pha
        jsr ToCollision
        pla
        tax
        rts
CLAxePhase
        byte 12,13,14,13
'''
entry=r'''
; bank1 live lookup: normalized X index, raw signed DY, context, monsterY.
CLService
'''
select=r'''
        lda Ptr+1
        and #1
        beq CLClassZero
        lda Ptr
        clc
        adc #15
        bne CLClassReady
CLClassZero
        lda Ptr
CLClassReady
        tax
'''
lookup=r'''
        lda Tmp2
        clc
        adc #18
        tay
        lda CLDiv,y
        clc
        adc CLRowBase,x
        tax
        lda CLChunkIndex,x
        tax
        lda CLMod,y
        sta Candidate
        lda CLChunkOffset,x
        clc
        adc Candidate
        cpx #42
        bcc CLPage0
        cpx #84
        bcc CLPage1
        tax
        lda CLChunk2,x
        jmp CLMask
CLPage1
        tax
        lda CLChunk1,x
        jmp CLMask
CLPage0
        tax
        lda CLChunk0,x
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
        cmp #1
        rts
'''
# exact B uses same sparse removal + hinge code as prior passing diagnostic,
# with precombined parity mask lookup replacing two Ideal calls.
correction=r'''
        bcc CLHinge
        lda Ptr+1
        cmp #26
        beq CLRemoveLow
        cmp #34
        bne CLHit
        lda Ptr
        clc
        adc #15
        bne CLRemove
CLRemoveLow
        lda Ptr
CLRemove
        tax
        ldy CLRStart,x
        lda CLRStart+1,x
        sta Candidate
CLRemoveLoop
        cpy Candidate
        beq CLHit
        lda CLRdy,y
        cmp Tmp2
        beq CLRemoveCheck
        iny
        bne CLRemoveLoop
CLRemoveCheck
        ldx Tmp
        cpx #8
        bcs CLRemoveHigh
        lda CLRLo,y
        bcc CLRemoveTest
CLRemoveHigh
        lda CLRHi,y
CLRemoveTest
        and CLBitMask,x
        beq CLHit
        bne CLMiss
CLHinge
        lda Ptr+1
        sec
        sbc #24
        cmp #16
        bcs CLMiss
        eor #15
        lsr
        ldx Ptr
        clc
        adc CLPoseBase,x
        tax
        lda CLMRow,x
        sta Candidate
        lda Ptr+1
        sec
        sbc Tmp2
        eor #255
        clc
        adc #43
        ldx Ptr
        cpx #12
        bcs CLHAxe
        cmp #13
        bcs CLMiss
        clc
        adc CLGirlBase,x
        tay
        lda CLGUnion,y
        jmp CLProject
CLHAxe
        cmp #9
        bcs CLMiss
        lda #255
CLProject
        sta Tmp2
        lda Candidate
        clc
        adc Tmp
        tax
        lda CLProjected,x
        and Tmp2
        cmp #1
        jmp ToGameReturn
CLHit
        sec
        jmp ToGameReturn
CLMiss
        clc
        jmp ToGameReturn
'''
# use exact same normalized table model as approved bench. C conservative
# class 24..37. A restricted ideal model, B exact union.
def class_mask(kind,cl,c,dy):
 if kind=='A':return I[c].get(dy,0)
 if cl==0:return I[c].get(dy,0)|I[c].get(dy+1,0) # even monster origin
 if cl==1:return I[c].get(dy,0)
 v=0
 for y in range(24,38):
  i,r=oracle(c,y,dy);v|=i|r
 return v
def tables(kind):
 n={'A':1,'B':2,'C':3}[kind]
 rows=[tuple(class_mask(kind,cl,c,d) for d in range(-18,12)) for cl in range(n) for c in range(15)]
 masks=sorted(set(v for row in rows for v in row)); mi={v:i for i,v in enumerate(masks)}
 chunks=sorted(set(tuple(mi[v] for v in row[j:j+6]) for row in rows for j in range(0,30,6))); ci={t:i for i,t in enumerate(chunks)}
 assert len(chunks)<=126
 idx=[ci[tuple(mi[v] for v in row[j:j+6])] for row in rows for j in range(0,30,6)]
 assert len(idx)<=256
 data=asmbytes('CLRowBase',[i*5 for i in range(len(rows))])+asmbytes('CLDiv',[i//6 for i in range(30)])+asmbytes('CLMod',[i%6 for i in range(30)])+asmbytes('CLChunkIndex',idx)+asmbytes('CLChunkOffset',[(i%42)*6 for i in range(len(chunks))])+asmbytes('CLDictLo',[v&255 for v in masks])+asmbytes('CLDictHi',[v>>8 for v in masks])+asmbytes('CLBitMask',[1<<(d&7) for d in range(15)])
 for p in range(3):data+=asmbytes('CLChunk'+str(p),[v for t in chunks[p*42:(p+1)*42] for v in t] or [0])
 return data,{'classes':n,'unique_masks':len(masks),'chunks':len(chunks),'row_index_bytes':len(idx)}
for kind in ('A','B','C'):
 d=OUT/kind;d.mkdir(exist_ok=True)
 dst=d/'fullgame';shutil.copytree(BASE,dst,dirs_exist_ok=True,ignore=shutil.ignore_patterns('build','__pycache__'))
 game=(dst/'game.inc').read_text()
 start=game.index('        ; Signed modular interval:',game.index('\nContactLoop\n'));end=game.index('        lda #1\n        sta Dead',start)
 game=game[:start]+'        jsr CLBody\n        bcc ContactNext\n'+game[end:]
 start=game.index('        lda RectX\n',game.index('\nAttackMonster\n'));end=game.index('        inc MonsterHits',start)
 game=game[:start]+'        jsr CLAxe\n        bcc AttackNext\n'+game[end:]
 game+='\nCL_YBIAS = '+('15' if kind=='A' else '18')+'\nCL_BODY_RANGE = '+('27' if kind=='A' else '30')+'\nCL_AXE_RANGE = '+('23' if kind=='A' else '26')+'\n'+wrappers
 (dst/'game.inc').write_text(game)
 proto=(dst/'prototype.asm').read_text()
 proto=replace_once(proto,'        include "logic.inc"','        include "logic.inc"\n        include "collision_lab.inc"')
 proto=replace_once(proto,'        if * > $FF80','        if * > $FF70')
 proto=replace_once(proto,'        org $FF80','        org $FF70\nToCollision\n        lda $FFF7\n        if BANK = 1\n        jmp CLService\n        else\n        jmp $F000\n        endif\n        org $FF80')
 (dst/'prototype.asm').write_text(proto)
 if kind=='A': selection='        ldx Ptr\n'
 else:
  selection=select
  if kind=='C':selection='''        lda Ptr+1
        sec
        sbc #24
        cmp #14
        bcs CLParity
        lda Ptr
        clc
        adc #30
        bne CLClassReady
CLParity
'''+selection
 data,meta=tables(kind)
 if kind=='B':
  for k,label in [('offsets','CLRStart'),('rd','CLRdy'),('rl','CLRLo'),('rh','CLRHi'),('pbase','CLPoseBase'),('gbase','CLGirlBase'),('gUnion','CLGUnion'),('projected','CLProjected')]:data+=asmbytes(label,ns[k])
  data+=asmbytes('CLMRow',[ns['unique'].index(v)*15 for v in ns['mrows']])
  # long correction branches use inverse short branch / absolute jump
  lines=[];i=0
  for l in correction.splitlines():
   import re
   m=re.fullmatch(r'\s*(bcc|bcs|beq|bne) (CLHit|CLMiss|CLHinge)',l)
   if m:
    opp={'bcc':'bcs','bcs':'bcc','beq':'bne','bne':'beq'}[m[1]];lines.extend(['        '+opp+' CLBranch'+str(i),'        jmp '+m[2],'CLBranch'+str(i)]);i+=1
   else:lines.append(l)
  code=entry+selection+'        jsr CLLookup\n'+'\n'.join(lines)+'\nCLLookup\n'+lookup
 else:code=entry+selection+'        jsr CLLookup\n        jmp ToGameReturn\nCLLookup\n'+lookup
 (dst/'collision_lab.inc').write_text(code+data)
 with (d/'build.log').open('w') as f:
  p=subprocess.run(['sh','build.sh'],cwd=dst,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:
  print('BUILD_FAIL',kind,(d/'build.log').read_text()[-3000:],flush=True);continue
 b=(dst/'build/TheCabin_NTSC_F6.bin').read_bytes(); assert len(b)==16384
 # bank0/bank2 unchanged except new unused trampoline. bank3 all renderer
 # code assembled from unchanged source except addresses/call operands.
 for bank in (0,2):
  a=bank*4096;assert b[a:a+0xf70]==ns['base'][a:a+0xf70] and b[a+0xf80:a+4096]==ns['base'][a+0xf80:a+4096]
 (d/('TheCabin_CL1'+kind+'.bin')).write_bytes(b)
 meta.update(sha256=hashlib.sha256(b).hexdigest(),kind=kind,bytes=len(b))
 (d/'build.json').write_text(json.dumps(meta,indent=2));print('BUILT',json.dumps(meta),flush=True)
 if (d/'build.log').exists():print((d/'build.log').read_text(),flush=True)
 # source snapshot plus lists/symbols, independently rebuildable
 subprocess.run(['tar','-czf',str(d/'source.tar.gz'),'--exclude=build','-C',str(d),'fullgame'],check=True)
assert all((OUT/k/('TheCabin_CL1'+k+'.bin')).exists() for k in ('A','B','C')), 'one or more source builds failed'
