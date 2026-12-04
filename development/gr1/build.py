#!/usr/bin/env python3
"""Source-built gameplay experiments. Frozen RC2 is never modified.
G1: donor legs and FIRE restart. G2: also overlap, balance and faster actors.
G3: also bounded monster death animation and new effect.
"""
from pathlib import Path
import sys,hashlib,tarfile,shutil,re,json,subprocess,itertools
src=Path(sys.argv[1]).resolve();E=Path(sys.argv[2]).resolve();stage=int(sys.argv[3])
E.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='1e21e516c08983e985bbf2188b83a408ee6438cc558a2580fb9dc0e7bd4c9f5a'
def extract(d):
 d.mkdir(exist_ok=True,parents=True)
 with tarfile.open(src) as t:t.extractall(d,filter='data')
 return d/'fullgame'
def build(d,name):
 with (E/name).open('w') as f:q=subprocess.run(['sh','build.sh'],cwd=d,stdout=f,stderr=subprocess.STDOUT)
 print((E/name).read_text(),flush=True);q.check_returncode()
 return (d/'build/TheCabin_NTSC_F6.bin').read_bytes()
def sym(d,n):return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(d/f'build/bank{n}.sym').read_text(),re.M)}
def once(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a));return s.replace(a,b)
B=extract(E/'base');b=build(B,'base-build1.log')
assert sha(b)=='5e17f9dceb788381f875767b3169c37407782ea8b74cb02f11ec1bd8ec4cea83'
assert b==build(B,'base-build2.log')
D=extract(E/'candidate')
# Donor archive F46-optimized-native.zip SHA df9842...; exact nested JSON
# verified locally from Drive, archived below. Use only its final two leg rows.
donor=json.loads((Path(__file__).parent/'donor-poses.json').read_text())
assert donor['run0']==[24,24,56,88,24,24,8,100,68]
assert donor['run1']==[24,24,120,24,24,24,244,130,3]
S=sym(B,0)
def sprite(n,h):
 a=S['Sprite'+str(n)]-0xf000
 return list(b[a:a+h])
poses=[sprite(p,12) for p in range(3)]
new=[p[:10]+donor[k][-2:] for p,k in zip(poses,['stand','run0','run1'])]
r=(D/'render.inc').read_text()
for i,(o,n) in enumerate(zip(poses,new)):
 r=once(r,'Sprite'+str(i)+'\n        byte '+','.join(map(str,o)),'Sprite'+str(i)+'\n        byte '+','.join(map(str,n)))
(D/'render.inc').write_text(r)
# Exact v3 truth-table construction with new P0 geometry, frozen P1 geometry.
def rows(data,scale,shift,flip):
 return tuple(sum(((1<<scale)-1)<<(scale*i+shift) for i in range(8) if q&(128>>(7-i if flip else i))) for q in data)
mon=[rows(sprite(n,16),2,1,False) for n in (5,6,12)]
girl=[rows(p,1,0,f) for p in new for f in (0,1)]
def mask(c,my,dy):
 p,w,f=c//4,c//2%2,c%2;g=girl[2*(1+(p==1) if w else 0)+f];m=mon[p];r=0
 for j in range(12):
  line=my-dy+j;rel=line-my;sr=(39 if line in (41,42) else (line-1)//2*2+1)-my
  v=(m[rel] if 0<=rel<16 else 0)|(m[sr] if 1<=line<100 and 0<=sr<16 else 0)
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
assert len(classes)<=16 and len(vecs)<=64 and len(masks)<=256
maps=[[4*vi[v] for v in cl] for cl in classes]
V=[[mi[v[c]] for v in vecs for c in range(p*4,p*4+4)] for p in range(3)]
for my,dy,c in itertools.product(range(84),range(-18,12),range(12)):
 assert masks[V[c//4][maps[ys[my]][dy+18]+c%4]]==mask(c,my,dy)
def data(n,values):return n+'\n'+''.join('        byte '+','.join('$%02x'%v for v in values[i:i+16])+'\n' for i in range(0,len(values),16))
p=D/'collision_lab.inc';s=p.read_text().split('\nCLClassY\n')[0]+'\n'
s+=data('CLClassY',ys)+data('CLClassOff',[(i%8)*30 for i in range(len(classes))])+data('CLMap0',[v for row in maps[:8] for v in row])+data('CLMap1',[v for row in maps[8:] for v in row])
for k in range(3):s+=data('CLVec'+str(k),V[k])
s+=data('CLDictLo',[v&255 for v in masks])+data('CLDictHi',[v>>8 for v in masks])+data('CLBitMask',[1<<(d&7) for d in range(15)])
p.write_text(s)
# The result kernel stays at its exact old address. Remove duplicate
# rectangle code by using the already validated CLAttackRectX path; the
# extra Tmp/Tmp2 writes in SelectRender are dead before Logic/AfterLogic.
p=D/'game.inc';s=p.read_text()
a=s.index('\nAxeRect\n');z=s.index('\nSetDoorWait\n',a)
s=s[:a]+'''
AxeRect
        ldx Aim
AxeRectX
        jmp CLAttackRectX
'''+s[z:]
s=once(s,'CLAttackRect\n        ldx Aim\n','CLAttackRect\n        ldx Aim\nCLAttackRectX\n')
s=once(s,'        jsr SaveBest\nDeadHold\n        inc FrameCnt\n        jmp WaitOver','''        jsr SaveBest
        lda #1
        sta PrevFire
DeadHold
        lda Dead
        cmp #72
        bcc GRDeadWait
        lda $0C
        bmi GRRelease
        lda PrevFire
        bne GRDeadWait
        jmp StartGame
GRRelease
        lda #0
        sta PrevFire
GRDeadWait
        inc FrameCnt
        jmp WaitOver''')
# Keep original visual result kernel address and absolute branch-page behavior.
s=once(s,'\nGameBankEnd\n','\n        ds $F734-*,$EA\nGameBankEnd\n')
if stage>=2:
 # 1.25 axial / 226/256 diagonal, 0.25 axial /45/256 diagonal on ranks.
 # Generate signed 8.8 values for the exact active-low joystick map.
 dirs=[(0,0),(0,1),(0,-1),(0,0),(1,0),(1,1),(1,-1),(1,0),(-1,0),(-1,1),(-1,-1),(-1,0),(0,0),(0,1),(0,-1),(0,0)]
 dx=[];dy=[]
 for axial,diag in [(320,226),(64,45)]:
  for x,y in dirs:
   k=diag if x and y else axial
   dx.append(x*k);dy.append(y*k)
 for name,arr,hi in [('DXLow',dx,False),('DXHigh',dx,True),('DYLow',dy,False),('DYHigh',dy,True)]:
  s=re.sub(r'(?m)^'+name+r'\n        byte [^\n]+',name+'\n        byte '+','.join(str((v>>8 if hi else v)&255) for v in arr),s,count=1)
 # Store origin in Game-only old-length/base scratch. Sweep rank probe
 # includes two axial pixels; clamp signed wrap rather than skipping a step.
 s=once(s,'GirlMoving\n        lda GirlX\n        sta RectX\n        lda GirlY\n        sta RectY','GirlMoving\n        lda GirlX\n        sta OldLen\n        sta RectX\n        lda GirlY\n        sta OldBase\n        sta RectY')
 s=once(s,'        inc RectW\n        jmp ProbeY','        inc RectW\n        inc RectW\n        jmp ProbeY')
 s=once(s,'''ProbeLeft
        lda RectX
        beq ProbeY
        dec RectX
        inc RectW
''','''ProbeLeft
        lda RectX
        beq ProbeY
        dec RectX
        inc RectW
        beq ProbeY
        lda RectX
        beq ProbeY
        dec RectX
        inc RectW
''')
 s=once(s,'        inc RectH\n        jmp GirlProbe','        inc RectH\n        inc RectH\n        jmp GirlProbe')
 s=once(s,'''ProbeUp
        lda RectY
        beq GirlProbe
        dec RectY
        inc RectH
''','''ProbeUp
        lda RectY
        beq GirlProbe
        dec RectY
        inc RectH
        lda RectY
        beq GirlProbe
        dec RectY
        inc RectH
''')
 s=once(s,'''        cmp #97
        bcs GirlYVelocity
        sta GirlX''','''        cmp #97
        bcc GRXStore
        lda DXHigh,x
        bmi GRXZero
        lda #96
        bne GRXStore
GRXZero
        lda #0
GRXStore
        sta GirlX''')
 s=once(s,'''        cmp #89
        bcs GirlWalk
        sta GirlY
GirlWalk
        lda #1
        sta Walk
MoveDone
        rts''','''        cmp #89
        bcc GRYStore
        lda DYHigh,x
        bmi GRYZero
        lda #88
        bne GRYStore
GRYZero
        lda #0
GRYStore
        sta GirlY
GirlWalk
        lda GirlX
        cmp OldLen
        bne GRMoving
        lda GirlY
        cmp OldBase
        beq MoveDone
GRMoving
        inc Walk
MoveDone
        rts''')
 # Both living slots get an independent fractional service each frame.
 # Old stun/knock cadence stays at the original 30Hz per slot.
 s=once(s,'''        ; One monster movement service each frame; both contact tests every frame.
        lda Tick
        and #1
        sta Actor
        jsr MonsterStep
''','''        lda #0
        sta Actor
        jsr MonsterStep
        inc Actor
        jsr MonsterStep
''')
 s=once(s,'MonsterAlive\n        lda Stun,x\n        beq Chase\n        dec Stun,x','MonsterAlive\n        lda Stun,x\n        beq Chase\n        lda Tick\n        and #1\n        cmp Actor\n        bne MonsterDone\n        dec Stun,x')
 s=once(s,'''        and #63
        clc
        adc #90
        adc Tmp
        sta Speed,x''','''        and #31
        sta Speed,x
        lda Tmp
        lsr
        clc
        adc Speed,x
        adc #154
        sta Speed,x''')
 # Normal 1..2 32-frame ticks; Expert 1 tick. Closed timings unchanged.
 s=once(s,'''        and #7
        clc
        adc #6
        sta DoorTimer,x''','''        and #1
        clc
        adc #1
        sta DoorTimer,x''')
 s=once(s,'''        and #7
        clc
        adc #4
        sta DoorTimer,x''','''        lda #1
        sta DoorTimer,x''')
 # Reclaim genuinely dead bytes; preserve result location, no visible edits.
 s=once(s,'        ds 6,$EA ; preserve all following addresses, unreachable padding\n','')
 s=once(s,'        ds 5,$EA\n\nWaitOver','\nWaitOver')
 s=once(s,'Fire\n        lda $0C\n        sta Input\nFireSampled','FireSampled')
 s=once(s,'''        ldy MonX,x
        lda MonsterTints,y
        sta ObjectTint''','''        lda #0
        sta ObjectTint''')
 s=once(s,'MonsterTints\n        byte $00,$00,$00,$00,$00,$00\n','')
 # No cross-prefix incompatibility: PrepRows already merges both actual
 # spans by OR. Independent owners, bounds, damage, timers remain.
 p2=D/'logic.inc';l=p2.read_text()
 l=once(l,'''        jsr CheckPair
        bcc UndoGrow
        inc Growth''','''        inc Growth''')
 l=once(l,'''UndoGrow
        ldx Owner
        lda OldLen
        sta Length,x
GrowBlocked''','''GrowBlocked''')
 l=once(l,'byte 2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3','byte 12,12,12,12,12,12,12,12,18,18,18,18,18,18,18,18')
 p2.write_text(l)
if stage>=3:
 # A killed slot retains its anchor and uses Stun as corpse countdown.
 # HP remains zero; never participates in body/axe contact. Spawn clears Stun.
 # Reuse the vacant normal P1 slot only when swing is inactive; no new
 # hardware or actor. A living selected slot or active axe always wins.
 s=once(s,'''        lda HP,x
        bne MonsterAlive
        lda Tick''','''        lda HP,x
        bne MonsterAlive
        lda Stun,x
        beq GRNoCorpseTick
        dec Stun,x
GRNoCorpseTick
        lda Tick''')
 s=once(s,'''AttackKill
        jsr SetDoorWait
        lda #0
        jsr PlaySfx''','''AttackKill
        lda #18
        sta Stun,x
        jsr SetDoorWait
        lda #8
        jsr PlaySfx''')
 s=once(s,'''        lda HP,x
        bne ShowMonster
        txa''','''        lda HP,x
        bne ShowMonster
        lda Swing
        bne GRFallback
        lda Stun,x
        bne GRCorpse
GRFallback
        txa''')
 s=once(s,'''        lda HP,x
        bne ShowMonster
AxeScheduled''','''        lda HP,x
        bne ShowMonster
        lda Swing
        bne AxeScheduled
        lda Stun,x
        bne GRCorpse
AxeScheduled''')
 # Use live monster sprite 5 and same anchor, dissolve via existing mask and tint.
 # Body bits are mirror-safe symmetric; no live art changes.
 s=once(s,'\nShowMonster\n','''
GRCorpse
        lda MonsterX,x
        sta ObjectX
        lda MonsterY,x
        sta ObjectY
        lda Stun,x
        cmp #9
        bcc GRCorpseLate
        lda #$18
        sta ObjectTint
        lda #$3C
        bne GRCorpseMask
GRCorpseLate
        lda #$06
        sta ObjectTint
        lda #$18
GRCorpseMask
        sta ObjectMask
        lda #5
        bne SetObject
ShowMonster
''')
 for a,z in [('byte 0,0,0,1,1,1,0,1','byte 0,0,0,1,1,1,0,1,0'),('byte 8,4,12,3,2,12,8,4','byte 8,4,12,3,2,12,8,4,15'),('byte 2,12,18,28,6,4,10,20','byte 2,12,18,28,6,4,10,20,23'),('byte 4,6,12,18,4,48,6,10','byte 4,6,12,18,4,48,6,10,12')]:
  s=once(s,a,z)
if stage>=2:
 # Correct out-of-range branch and compress the 64-byte HP table into exact
 # thresholds (28/21/12/2/1 entries), preserving RNG consumption.
 s=once(s,'        cmp Actor\n        bne MonsterDone\n        dec Stun,x','        cmp Actor\n        beq GRStunService\n        rts\nGRStunService\n        dec Stun,x')
 s=once(s,'''        and #63
        tay
        lda HpTable,y
        sta HP,x''','''        and #63
        ldy #1
        cmp #28
        bcc GRHp
        iny
        cmp #49
        bcc GRHp
        iny
        cmp #61
        bcc GRHp
        iny
        cmp #63
        bcc GRHp
        iny
GRHp
        tya
        sta HP,x''')
 i=s.index('\nHpTable\n');j=s.index('\nSfxChan\n',i);s=s[:i]+s[j:]
 # Expert has additional 16/256 movement probability; maximum249.
 s=once(s,'        adc #154\n        sta Speed,x','        adc #154\n        bit $0282\n        bvc GRSpeedReady\n        clc\n        adc #16\nGRSpeedReady\n        sta Speed,x')
 # Exact prospective step (including carry from the fraction), not an
 # unconditional two-pixel box. Overlap OR: at most one drag effect.
 i=s.index('        lda DXHigh,x\n        bmi ProbeLeft');j=s.index('\nGirlProbe\n',i)
 s=s[:i]+'''        lda XFrac
        clc
        adc DXLow,x
        lda DXHigh,x
        adc #0
        beq ProbeY
        bmi ProbeLeft
        clc
        adc RectW
        sta RectW
        jmp ProbeY
ProbeLeft
        tay
GRProbeLeft
        lda RectX
        beq ProbeY
        dec RectX
        inc RectW
        iny
        bne GRProbeLeft
ProbeY
        lda YFrac
        clc
        adc DYLow,x
        lda DYHigh,x
        adc #0
        beq GirlProbe
        bmi ProbeUp
        clc
        adc RectH
        sta RectH
        jmp GirlProbe
ProbeUp
        tay
GRProbeUp
        lda RectY
        beq GirlProbe
        dec RectY
        inc RectH
        iny
        bne GRProbeUp'''+s[j:]
 # Game-only scratch OldLen/OldLen+1, previously used only in Logic
 # or visible PrepRows. Edges ($92) was unused. Clear on every MoveGirl.
 s=once(s,'MoveGirl\n        lda #0\n        sta Walk','MoveGirl\n        lda #0\n        sta Walk\n        sta Edges')
 s=once(s,'        sta OldBase\n        sta RectY','        sta OldLen+1\n        sta RectY')
 s=once(s,'        cmp OldBase\n        beq MoveDone','        cmp OldLen+1\n        beq MoveDone')
 s=once(s,'''GRMoving
        inc Walk
MoveDone
        rts''','''GRMoving
        inc Walk
        ldx #0
        lda GirlX
        sec
        sbc OldLen
        bne GRDelta
        inx
        lda GirlY
        sec
        sbc OldLen+1
GRDelta
        cmp #2
        beq GRDoSweep
        cmp #254
        bne MoveDone
GRDoSweep
        jmp GRSweep
MoveDone
        rts''')
 # Final contact and midpoint contact use same exact new body table.
 # Sequential model: girl moves first, then each monster moves <=1.
 # DoorTouch still precedes death resolution, death still precedes FIRE.
 s=once(s,'''Contact
        jsr ToCollision
        bcc CLContactDone
        lda #1''','''Contact
        jsr ToCollision
        bcs GRLethal
        lda Edges
        beq CLContactDone
GRLethal
        lda #1''')
 # Reclaim duplicate diagnostic origin preamble (no runtime callers).
 i=s.index('\nCLAxeGroup\n');j=s.index('\nCLAxePrepared\n',i)
 s=s[:i]+'\nCLAxeGroup\n        jsr CLAttackRect'+s[j:]
 s+='''
; For a two-pixel axial move, test the actual intermediate position
; against both pre-move monsters, using the same body oracle. Store only
; the resulting lethal flag; restore destination before MonsterStep.
GRSweep
        lda GirlX,x
        sta NewX
        clc
        adc OldLen,x
        lsr
        sta GirlX,x
        txa
        pha
        jsr ToCollision
        bcc GRNoSweepHit
        inc Edges
GRNoSweepHit
        pla
        tax
        lda NewX
        sta GirlX,x
        rts
'''
if stage>=2:
 # FaceTable is just the active-low horizontal switch pair. Preserve every
 # original value/keep-facing case while reclaiming ten bytes.
 s=once(s,'        lda FaceTable,x\n        bmi NoNewFace\n        sta Facing','        txa\n        and #12\n        beq NoNewFace\n        cmp #12\n        beq NoNewFace\n        and #8\n        sta Facing')
 i=s.index('\nFaceTable\n');j=s.index('\nAimTable\n',i);s=s[:i]+s[j:]
if stage>=3:
 # Move corpse-only nonvisible setup into obsolete PairCheck entry. Its
 # 35-byte allocation is large enough; all original PairData and visible
 # bank2 bytes remain identical. Former growth callsite was removed.
 i=s.index('\nGRCorpse\n');j=s.index('\nShowMonster\n',i)
 s=s[:i]+'\nGRCorpseJump\n        jmp ToPair'+s[j:]
 s=s.replace('bne GRCorpse\n','bne GRCorpseJump\n')
 pp=D/'pair.inc';q=pp.read_text();i=q.index('PairCheck\n');j=q.index('        include "pair_data.inc"',i)
 q=q[:i]+'''PairCheck
GRCorpse
        lda MonsterX,x
        sta ObjectX
        lda MonsterY,x
        sta ObjectY
        ldy #$3C
        lda Stun,x
        cmp #9
        lda #$18
        bcs GRCorpseMask
        ldy #$18
        lda #$06
GRCorpseMask
        sty ObjectMask
        sta ObjectTint
        lda #5
        sta ObjectType
        jmp ToLogic
        ds $F023-*,$EA
'''+q[j:];pp.write_text(q)

# G4: defer the final collision/attack transaction into next VBLANK.
# Pending high bit in Edges, low bit holds midpoint witness.
# OS still samples input and updates both monsters, then next VBLANK
# commits door/contact/FIRE in original order before any render selection.
if stage>=4:
 s=once(s,'''        jsr CLDoorFast
        jsr Contact
        lda Dead
        bne GameEnd
        jsr FireSampled
GameEnd
        jmp WaitOver''','''        sec
        ror Edges
GameEnd
        jmp WaitOver''')
 s=once(s,'        inc Edges\nGRNoSweepHit','        inc Edges\n        inc Edges\nGRNoSweepHit')
 s=once(s,'SelectRender\n        lda Dead','''SelectRender
        bit Edges
        bpl GRNoPending
        asl Edges
        jsr CLDoorFast
        jsr Contact
        lda Dead
        bne GRNoPending
        jsr FireSampled
GRNoPending
        lda Dead''')
 s=once(s,'AxeRect\n        ldx Aim\nAxeRectX\n        jmp CLAttackRectX','AxeRect = CLAttackRect\nAxeRectX = CLAttackRectX')
 s=once(s,'        lda MonsterGait,y\n        nop\n        nop\n        bne SetObject','        lda MonsterGait,y\n        bne SetObject')

# G5: SyncTip sets empty upper to Base and empty lower to Base+12,
# Partial=0; row indices are clamped 0..12. Thus individual Length
# checks inside each row are redundant. Preserve row-major/lower-first.
if stage>=5:
 p5=D/'logic.inc';l5=p5.read_text()
 l5=once(l5,'RectRow\n        sty QY\n        lda Length+1\n        beq RectUpper','RectRow\n        sty QY')
 l5=once(l5,'RectUpper\n        lda Length\n        beq RectNextRow','RectUpper')
 p5.write_text(l5)
 # Use the logical tick's already latched difficulty for deferred kill wait.
 s=once(s,'SetDoorWait\n        jsr NextRand\n        bit $0282','SetDoorWait\n        jsr NextRand\n        bit RunMode')

# G6: Edges ($92) is MonsterDrag+1, NOT unused. Keep both monster drag
# counters intact. GRFlags overlays render-only Mix2+4, dead during
# Game and until PrepRows. Clear on every Game entry, even dead/reset.
if stage>=6:
 ram=D/'ram.inc'
 ram.write_text(ram.read_text()+'\n; GR6: temporary between Game and SelectRender, dead before PrepRows.\nGRFlags = $B8\n')
 s=s.replace('Edges','GRFlags')
 s=once(s,'Game\n        jsr UpdateSound','Game\n        lda #0\n        sta GRFlags\n        jsr UpdateSound')
 s=once(s,'        beq ExpertLong\n        lda Rand\n        lda #1','        beq ExpertLong\n        lda #1')

p.write_text(s)
v=build(D,'candidate-build1.log');assert v==build(D,'candidate-build2.log')
assert len(v)==16384
# Every visible renderer byte except the six approved leg bytes identical,
# including RC1 corrections, axe masks and all bank2 HUD/wood kernels.
diff0=[i for i in range(4096) if b[i]!=v[i]]
assert all(any(S['Sprite'+str(k)]-0xf000+10<=i<S['Sprite'+str(k)]-0xf000+12 for k in range(3)) for i in diff0)
assert b[8192+(0x23 if stage>=3 else 0):12288]==v[8192+(0x23 if stage>=3 else 0):12288]
sb,sv=sym(B,3),sym(D,3)
assert all(sb[k]==sv[k] for k in ['ResultScreen','ResultWaitBlank','ResultEnd','MonsterGait'])
assert b[12288+sb['ResultScreen']-0xf000:12288+sb['ResultEnd']-0xf000]==v[12288+sv['ResultScreen']-0xf000:12288+sv['ResultEnd']-0xf000]
out={'stage':stage,'baseline_sha256':sha(b),'sha256':sha(v),'bytes':len(v),'old_poses':poses,'new_poses':new,'body_classes':len(classes),'body_vectors':len(vecs),'body_masks':len(masks),'body_model_cases':84*30*12,'bank0_changed_bytes':len(diff0),'bank2_visible_identical':True,'bank2_corpse_helper':stage>=3,'result_kernel_identical':True,'changed_bytes':sum(a!=z for a,z in zip(b,v))}
(E/'build.json').write_text(json.dumps(out,indent=2));print('GR_BUILD',json.dumps(out),flush=True)
(E/f'TheCabin_G{stage}_NTSC_F6.bin').write_bytes(v)
with tarfile.open(E/'source.tar.gz','w:gz') as t:
 for f in D.iterdir():
  if f.name!='build':t.add(f,arcname='fullgame/'+f.name)
