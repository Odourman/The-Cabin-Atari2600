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
 with (E/name).open('w') as f:subprocess.run(['sh','build.sh'],cwd=d,stdout=f,stderr=subprocess.STDOUT,check=True)
 print((E/name).read_text(),flush=True)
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
p.write_text(s)
v=build(D,'candidate-build1.log');assert v==build(D,'candidate-build2.log')
assert len(v)==16384
# Every visible renderer byte except the six approved leg bytes identical,
# including RC1 corrections, axe masks and all bank2 HUD/wood kernels.
diff0=[i for i in range(4096) if b[i]!=v[i]]
assert all(any(S['Sprite'+str(k)]-0xf000+10<=i<S['Sprite'+str(k)]-0xf000+12 for k in range(3)) for i in diff0)
assert b[8192:12288]==v[8192:12288]
sb,sv=sym(B,3),sym(D,3)
assert all(sb[k]==sv[k] for k in ['ResultScreen','ResultWaitBlank','ResultEnd','MonsterGait'])
assert b[12288+sb['ResultScreen']-0xf000:12288+sb['ResultEnd']-0xf000]==v[12288+sv['ResultScreen']-0xf000:12288+sv['ResultEnd']-0xf000]
out={'stage':stage,'baseline_sha256':sha(b),'sha256':sha(v),'bytes':len(v),'old_poses':poses,'new_poses':new,'body_classes':len(classes),'body_vectors':len(vecs),'body_masks':len(masks),'body_model_cases':84*30*12,'bank0_changed_bytes':len(diff0),'bank2_identical':True,'result_kernel_identical':True,'changed_bytes':sum(a!=z for a,z in zip(b,v))}
(E/'build.json').write_text(json.dumps(out,indent=2));print('GR_BUILD',json.dumps(out),flush=True)
(E/f'TheCabin_G{stage}_NTSC_F6.bin').write_bytes(v)
with tarfile.open(E/'source.tar.gz','w:gz') as t:
 for f in D.iterdir():
  if f.name!='build':t.add(f,arcname='fullgame/'+f.name)
