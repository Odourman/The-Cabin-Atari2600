#!/usr/bin/env python3
"""RC1-A seam only; RC1-B also preblank HUD background and GRP1 latch.
Exact archived v3b, not root Z7. Build source, never patch ROM bytes."""
import sys,hashlib,tarfile,shutil,re,json
from pathlib import Path
import subprocess
I=Path(sys.argv[1]).resolve();E=Path(sys.argv[2]).resolve();variant=sys.argv[3]
E.mkdir(exist_ok=True,parents=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
source=I/'B/source.tar.gz'
assert sha(source.read_bytes())=='7cc6ef6226ec3caa9b39eb88f0636ada696dfe30fd73b04d6a8745836e8ebaa9'
def extract(d):
 d.mkdir(exist_ok=True,parents=True)
 with tarfile.open(source) as t:t.extractall(d,filter='data')
 return d/'fullgame'
def build(d,name):
 with (E/name).open('w') as f:subprocess.run(['sh','build.sh'],cwd=d,stdout=f,stderr=subprocess.STDOUT,check=True)
 print((E/name).read_text(),flush=True)
 return (d/'build/TheCabin_NTSC_F6.bin').read_bytes()
def sym(d):return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(d/'build/bank0.sym').read_text(),re.M)}
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
B=extract(E/'base');b=build(B,'base-build1.log')
assert sha(b)=='2dd544bad233ce9dc58ef1341b63f6063b853b7b7c9c849f9d2fb402ff20220b'
assert b==build(B,'base-build2.log')
D=extract(E/'candidate')
p=D/'render.inc';s=p.read_text()
if variant in ('A','B'):
 s=once(s,'''LeftHingeSeam
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0D
        sta $0F
        lda DoorBladeLeft
        sta $0E
        inx
''','''LeftHingeSeam
        lda (GirlPtr),y
        sta $1B
        lda #0
        sta $0D
        ; Keep zero in A; PF1 is sampled at clock 84 with a 2-clock delay.
        ; At y=56, incoming middle index is 4; next row index is 5.
        ldx DoorBladeLeft
        stx $0E
        sta $0F
        ldx #5
''')
 # LDX #5 is one byte longer than INX, same 2 cycles. Keep every sprite
 # address and all subsequent data/code addresses fixed. GirlY<=88;
 # 97 zero guard bytes still exceed the maximum backward pointer offset.
 s=once(s,'        ds 98,0\nSprite0','        ds 97,0\nSprite0')
if variant=='B':
 s=once(s,'''WaitBlank
        lda $0285
        bpl WaitBlank
        sta $02
        lda #0
        sta $01
        jmp ToTop
''','''        jmp RC1PreHud
        ds 11,$EA
''')
 s=once(s,'RenderEnd\n','''; Only during VBLANK, before original timer poll. Clear both P1 latches
; by writing GRP1 before GRP0, and set intended HUD background early.
; No positioning, NUSIZ, VDEL, visible floor, timer or game changes.
RC1PreHud
        lda #$2A
        sta $09
        lda #0
        sta $1C
        sta $1B
WaitBlank
        lda $0285
        bpl WaitBlank
        sta $02
        lda #0
        sta $01
        jmp ToTop
RenderEnd
''')
p.write_text(s)
v=build(D,'candidate-build1.log');assert v==build(D,'candidate-build2.log')
assert len(v)==16384 and b[4096:]==v[4096:], 'protected banks 1/2/3 must be byte identical'
old,new=sym(B),sym(D)
for k in ['Frame','Position','PrepRows','RowA','MidOdd','LeftHingeSeam','SpriteLo','SpriteHi']+[f'Sprite{i}' for i in range(13)]:
 if k not in ('SpriteLo','SpriteHi'):assert old[k]==new[k],(k,old[k],new[k])
for k in (0,1,2,3,4,5,6,7,8,9,10,12):
 n=16 if k in (5,6,12) else 12
 a=old['Sprite'+str(k)]-0xf000
 assert b[a:a+n]==v[a:a+n],k
assert b[old['Sprite0']-0xf000:old['RenderEnd']-0xf000]==v[new['Sprite0']-0xf000:old['RenderEnd']-0xf000], 'sprite/table bytes unchanged'
changes=[i+0xf000 for i,(x,y) in enumerate(zip(b[:4096],v[:4096])) if x!=y]
ranges=[]
for a in changes:
 if not ranges or a!=ranges[-1][-1]+1:ranges.append([a,a])
 else:ranges[-1][-1]=a
out=dict(variant=variant,baseline_sha=sha(b),sha256=sha(v),size=len(v),bank_1_2_3_identical=True,all_sprite_addresses_identical=True,bank0_changed_bytes=len(changes),ranges=[[hex(a),hex(z)] for a,z in ranges],labels={k:[hex(old[k]),hex(new[k])] for k in ('Frame','Position','PrepRows','RowA','MidOdd','LeftHingeSeam','RightHingeSeam','Sprite0','Sprite5','Sprite6','Sprite12','RenderEnd','WaitBlank')})
(E/'build.json').write_text(json.dumps(out,indent=2));print('RC1_BUILD',json.dumps(out),flush=True)
(E/'TheCabin_RC1.bin').write_bytes(v)
with tarfile.open(E/'source.tar.gz','w:gz') as t:
 for f in D.iterdir():
  if f.name!='build':t.add(f,arcname='fullgame/'+f.name)
