#!/usr/bin/env python3
"""RC2 render-only experiment against exact archived RC1-B."""
import sys,hashlib,tarfile,shutil,re,json,subprocess
from pathlib import Path
src=Path(sys.argv[1]).resolve();E=Path(sys.argv[2]).resolve();E.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='dec057f8b8ac9d1f33c5e4aa0e72461fd036e7d4dbcfcfc5786f8cb5b4ac62d2'
def extract(d):
 d.mkdir(exist_ok=True,parents=True)
 with tarfile.open(src) as t:t.extractall(d,filter='data')
 return d/'fullgame'
def build(d,name):
 with (E/name).open('w') as f:subprocess.run(['sh','build.sh'],cwd=d,stdout=f,stderr=subprocess.STDOUT,check=True)
 print((E/name).read_text(),flush=True)
 return (d/'build/TheCabin_NTSC_F6.bin').read_bytes()
def sym(d):return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(d/'build/bank3.sym').read_text(),re.M)}
B=extract(E/'base');b=build(B,'base-build1.log')
assert sha(b)=='8040a7f6923254b5f9bd08343ee15fafafdca63ec898e3b664d1b29b423f2340'
assert b==build(B,'base-build2.log')
D=extract(E/'candidate');p=D/'game.inc';s=p.read_text()
a='''MaskReady
        sta ObjectMask
        ldx SwingAim
        lda AxeType,x
        jmp SetObject
'''
q='''MaskReady
        sta ObjectMask
        jmp RC2ClipAxe
        ds 5,$EA
'''
assert s.count(a)==1
p.write_text(s.replace(a,q)+'''
; RC2: nonvisible axe-only preparation. RC1-B P1 anchor is ObjectX+31,
; physical floor x28..131 inclusive. Original mask already keeps all
; left-clipped pixels at x31 or greater. For positive origins >=94,
; retain first max(0,101-ObjectX) displayed columns, intersect old mask.
; REFP1 reflection is applied by TIA after the mask. No logical rect edits.
RC2ClipAxe
        php
        ldx ObjectX
        bmi RC2MaskDone
        cpx #94
        bcc RC2MaskDone
        lda #100
        sec
        sbc ObjectX
        bcc RC2MaskEmpty
        tax
        lda ObjectFlip
        and #8
        bne RC2MaskLow
        lda AxeMask,x
        bne RC2MaskAnd
RC2MaskLow
        lda AxeMaskLow,x
RC2MaskAnd
        and ObjectMask
        sta ObjectMask
        jmp RC2MaskDone
RC2MaskEmpty
        lda #0
        sta ObjectMask
RC2MaskDone
        plp
        ldx SwingAim
        lda AxeType,x
        jmp SetObject
RC2End
''')
v=build(D,'candidate-build1.log');assert v==build(D,'candidate-build2.log')
old,new=sym(B),sym(D)
assert len(v)==16384 and b[:12288]==v[:12288] and b[0x3f70:]==v[0x3f70:]
assert all(new[k]==z for k,z in old.items() if k in new),[(k,z,new[k]) for k,z in old.items() if k in new and new[k]!=z]
assert new['RC2ClipAxe']==0xff2e and new['RC2End']<=0xff70
changes=[i+0xf000 for i,(x,y) in enumerate(zip(b[12288:],v[12288:])) if x!=y]
assert all(old['MaskReady']+2<=i<old['WaitOver'] or new['RC2ClipAxe']<=i<new['RC2End'] for i in changes)
out={'baseline_sha':sha(b),'sha256':sha(v),'bytes':len(v),'changed_bytes':len(changes),'changed_addresses':[hex(x) for x in changes],'unchanged_banks':[0,1,2],'same_old_symbols':True,'new_code':[hex(new['RC2ClipAxe']),hex(new['RC2End'])],'free_before_stubs':0xff70-new['RC2End']}
(E/'build.json').write_text(json.dumps(out,indent=2));print('RC2_BUILD',json.dumps(out),flush=True)
(E/'TheCabin_RC2.bin').write_bytes(v)
with tarfile.open(E/'source.tar.gz','w:gz') as t:
 for f in D.iterdir():
  if f.name!='build':t.add(f,arcname='fullgame/'+f.name)
