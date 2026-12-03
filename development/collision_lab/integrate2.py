#!/usr/bin/env python3
"""CL1 second integration: grouped body bank service; shared axe origin, local axe lookup.
A ideal restricted, B exact position-dependent union, C three-class union.
Builds source with DASM, no binary patches. Frozen renderer banks preserved.
"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
# Reuse extraction, known correction data, wrappers and helper functions, not v1 builds.
exec((ROOT/'development/collision_lab/integrate.py').read_text().split("for kind in ('A','B','C'):")[0])
# body group: one F6 entry and one return, both actors in original priority order.
body=r'''
CLService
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
        sta Tmp2
        clc
        adc #CL_YBIAS
        cmp #CL_BODY_RANGE
        bcs CLBodyNext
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
        bne CLBRun
        lda Ptr
        eor #1
        sta Ptr
        lda #14
        sec
        sbc Tmp
        sta Tmp
CLBRun
        lda MonsterY,x
        sta Ptr+1
        txa
        pha
        jsr CLCheck
        pla
        tax
        bcs CLBReturnHit
CLBodyNext
        dex
        bpl CLBodyLoop
        clc
        jmp ToGameReturn
CLBReturnHit
        sec
        jmp ToGameReturn
CLCheck
'''
# local axe group; computes unclipped origin once. No new RAM, no bank call.
axe=r'''
CLAxeGroup
        ldy Aim
        lda GirlX
        clc
        adc AxeDX,y
        sta Tmp
        lda GirlY
        clc
        adc AxeDY,y
        sta Tmp2
        lda Tick
        and #24
        lsr
        lsr
        lsr
        tay
        lda CLAPhase,y
        sta Candidate
        ldx #1
CLAxeLoop
        lda HP,x
        beq CLANext
        lda MonsterX,x
        sec
        sbc Tmp
        clc
        adc #12
        cmp #15
        bcs CLANext
        sta Ptr
        lda MonsterY,x
        sec
        sbc Tmp2
        clc
        adc #CL_YBIAS
        cmp #CL_AXE_RANGE
        bcs CLANext
        sta Ptr+1
        lda ChaseDir,x
        cmp #1
        bne CLARun
        lda #14
        sec
        sbc Ptr
        sta Ptr
CLARun
        ldy MonsterY,x
        lda CLAYClass,y
        clc
        adc Candidate
        tay
        txa
        pha
        ldx CLARowSel,y
        lda CLARowOff,x
        clc
        adc Ptr+1
        cpx #9
        bcc CLAGroup0
        tax
        lda CLAData1,x
        jmp CLAMask
CLAGroup0
        tax
        lda CLAData0,x
CLAMask
        tax
        ldy Ptr
        cpy #8
        bcs CLAHi
        lda CLADictLo,x
        bcc CLATest
CLAHi
        lda CLADictHi,x
CLATest
        and CLABitMask,y
        cmp #1
        pla
        tax
        bcs CLAHit
CLANext
        dex
        bpl CLAxeLoop
        clc
        rts
CLAHit
        sec
        rts
CLAPhase
        byte 0,1,2,1
'''
def axedata(kind):
 bias=15 if kind=='A' else 18; w=bias+8
 classes=[]; yclass=[]
 for my in range(84):
  rows=[]
  for c in range(12,15):
   row=[]
   for dy in range(-bias,8):
    i,r=oracle(c,my,dy)
    if kind=='A':v=i
    elif kind=='B':v=i|r
    else:v=class_mask('C',2 if 24<=my<38 else my%2,c,dy)
    row.append(v)
   rows.append(tuple(row))
  rows=tuple(rows)
  if rows not in classes:classes.append(rows)
  yclass.append(classes.index(rows)*3)
 unique=[]; rs=[]
 for cc in classes:
  for row in cc:
   if row not in unique:unique.append(row)
   rs.append(unique.index(row))
 assert len(unique)<=18 and w*9<=256
 masks=sorted(set(v for row in unique for v in row)); mi={v:i for i,v in enumerate(masks)}
 data=asmbytes('CLAYClass',yclass)+asmbytes('CLARowSel',rs)+asmbytes('CLARowOff',[(i%9)*w for i in range(len(unique))])
 for j in range(2):data+=asmbytes('CLAData'+str(j),[mi[v] for row in unique[j*9:(j+1)*9] for v in row] or [0])
 data+=asmbytes('CLADictLo',[v&255 for v in masks])+asmbytes('CLADictHi',[v>>8 for v in masks])+asmbytes('CLABitMask',[1<<(d&7) for d in range(15)])
 return data,{'axe_classes':len(classes),'axe_rows':len(unique),'axe_masks':len(masks)}
def body_data(kind):
 n={'A':1,'B':2,'C':3}[kind];bias=15 if kind=='A' else 18;w=bias+12
 rows=[tuple(class_mask(kind,cl,c,d) for d in range(-bias,12)) for cl in range(n) for c in range(12)]
 masks=sorted(set(v for row in rows for v in row));mi={v:i for i,v in enumerate(masks)}
 md=asmbytes('CLDictLo',[v&255 for v in masks])+asmbytes('CLDictHi',[v>>8 for v in masks])+asmbytes('CLBitMask',[1<<(d&7) for d in range(15)])
 tail=r'''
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
 if kind!='B':
  # direct dictionary index. 8 rows per <=240-byte group.
  groups=(len(rows)+7)//8
  data=asmbytes('CLRowOff',[(i%8)*w for i in range(len(rows))])+md
  code=f'        lda Tmp2\n        clc\n        adc #{bias}\n        clc\n        adc CLRowOff,x\n'
  for j in range(groups-1):code+=f'        cpx #{8*(j+1)}\n        bcc CLGroup{j}\n'
  code+=f'        jmp CLGroup{groups-1}\n'
  for j in range(groups):
   code+=f'CLGroup{j}\n        tax\n        lda CLData{j},x\n        jmp CLMask\n'
   data+=asmbytes('CLData'+str(j),[mi[v] for row in rows[j*8:(j+1)*8] for v in row])
  return code+tail,data,{'body_classes':n,'body_masks':len(masks),'body_index_bytes':len(rows)*w}
 # Exact B body compressed 6-byte chunks; two pages only, no axe data.
 assert w==30
 chunks=sorted(set(tuple(mi[v] for v in row[j:j+6]) for row in rows for j in range(0,30,6)));ci={t:i for i,t in enumerate(chunks)}
 assert len(chunks)<=84
 idx=[ci[tuple(mi[v] for v in row[j:j+6])] for row in rows for j in range(0,30,6)]
 data=asmbytes('CLRowBase',[i*5 for i in range(len(rows))])+asmbytes('CLDiv',[i//6 for i in range(30)])+asmbytes('CLMod',[i%6 for i in range(30)])+asmbytes('CLChunkIndex',idx)+asmbytes('CLChunkOffset',[(i%42)*6 for i in range(len(chunks))])+md
 for p in range(2):data+=asmbytes('CLChunk'+str(p),[v for t in chunks[p*42:(p+1)*42] for v in t] or [0])
 code=r'''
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
        tax
        lda CLChunk1,x
        jmp CLMask
CLPage0
        tax
        lda CLChunk0,x
'''
 return code+tail,data,{'body_classes':n,'body_masks':len(masks),'body_chunks':len(chunks),'body_index_bytes':len(idx)}
for kind in ('A','B','C'):
 d=OUT/kind;d.mkdir(exist_ok=True)
 dst=d/'fullgame';shutil.copytree(BASE,dst,dirs_exist_ok=True,ignore=shutil.ignore_patterns('build','__pycache__'))
 game=(dst/'game.inc').read_text()
 start=game.index('\nContact\n');end=game.index('\nDoorTouch\n',start)
 death=game[game.index('        lda #1\n        sta Dead',start):game.index('\nContactNext\n',start)]
 game=game[:start]+'\nContact\n        jsr ToCollision\n        bcc CLContactDone\n'+death+'\nCLContactDone\n        rts\n'+game[end:]
 start=game.index('\nAxeHasArea\n');end=game.index('        inc MonsterHits',start)
 game=game[:start]+'\nAxeHasArea\n        jsr CLAxeGroup\n        bcc AttackNoMonster\n'+game[end:]
 start=game.index('\nAttackNext\n');end=game.index('\nAttackNoMonster\n',start);game=game[:start]+game[end:]
 constants='\nCL_YBIAS = '+('15' if kind=='A' else '18')+'\nCL_BODY_RANGE = '+('27' if kind=='A' else '30')+'\nCL_AXE_RANGE = '+('23' if kind=='A' else '26')+'\n'
 a_data,a_meta=axedata(kind)
 game+=constants+axe+a_data;(dst/'game.inc').write_text(game)
 proto=(dst/'prototype.asm').read_text()
 proto=replace_once(proto,'        include "logic.inc"','        include "logic.inc"\n'+constants+'        include "collision_lab.inc"')
 proto=replace_once(proto,'        if * > $FF80','        if * > $FF70')
 proto=replace_once(proto,'        org $FF80','        org $FF70\nToCollision\n        lda $FFF7\n        if BANK = 1\n        jmp CLService\n        else\n        jmp $F000\n        endif\n        org $FF80')
 (dst/'prototype.asm').write_text(proto)
 if kind=='A':selection='        ldx Ptr\n'
 else:
  selection=select.replace('adc #15','adc #12')
  if kind=='C':selection='''        lda Ptr+1
        sec
        sbc #24
        cmp #14
        bcs CLParity
        lda Ptr
        clc
        adc #24
        bne CLClassReady
CLParity
'''+selection
 b_code,b_data,b_meta=body_data(kind)
 if kind=='B':
  # keep previous validated removal records and exact hinge projection for body only.
  fix=correction.replace('        jmp ToGameReturn','        rts')
  fix=fix.replace('        cpx #12\n        bcs CLHAxe\n','').replace('        jmp CLProject\nCLHAxe\n        cmp #9\n        bcs CLMiss\n        lda #255\n','')
  lines=[];i=0
  for l in fix.splitlines():
   import re
   m=re.fullmatch(r'\s*(bcc|bcs|beq|bne) (CLHit|CLMiss|CLHinge)',l)
   if m:
    opp={'bcc':'bcs','bcs':'bcc','beq':'bne','bne':'beq'}[m[1]];lines.extend(['        '+opp+' CLBranch'+str(i),'        jmp '+m[2],'CLBranch'+str(i)]);i+=1
   else:lines.append(l)
  code=body+selection+'        jsr CLLookup\n'+'\n'.join(lines)+'\nCLLookup\n'+b_code
  for k,label in [('offsets','CLRStart'),('rd','CLRdy'),('rl','CLRLo'),('rh','CLRHi'),('pbase','CLPoseBase'),('gbase','CLGirlBase'),('gUnion','CLGUnion'),('projected','CLProjected')]:b_data+=asmbytes(label,ns[k])
  b_data+=asmbytes('CLMRow',[ns['unique'].index(v)*15 for v in ns['mrows']])
 else:code=body+selection+'        jmp CLLookup\nCLLookup\n'+b_code
 (dst/'collision_lab.inc').write_text(code+b_data)
 with (d/'build.log').open('w') as f:p=subprocess.run(['sh','build.sh'],cwd=dst,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:
  print('BUILD_FAIL',kind,(d/'build.log').read_text()[-3000:],flush=True);continue
 b=(dst/'build/TheCabin_NTSC_F6.bin').read_bytes();assert len(b)==16384
 for bank in (0,2):
  a=bank*4096;assert b[a:a+0xf70]==ns['base'][a:a+0xf70] and b[a+0xf80:a+4096]==ns['base'][a+0xf80:a+4096]
 (d/('TheCabin_CL1'+kind+'.bin')).write_bytes(b)
 meta=dict(a_meta,**b_meta,sha256=hashlib.sha256(b).hexdigest(),kind=kind,bytes=len(b),grouped_body=True,local_axe=True)
 (d/'build.json').write_text(json.dumps(meta,indent=2));print('BUILT',json.dumps(meta),flush=True);print((d/'build.log').read_text(),flush=True)
 subprocess.run(['tar','-czf',str(d/'source.tar.gz'),'--exclude=build','-C',str(d),'fullgame'],check=True)
assert all((OUT/k/('TheCabin_CL1'+k+'.bin')).exists() for k in ('A','B','C')), 'one or more source builds failed'
