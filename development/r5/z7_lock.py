"""Compare exact native Z6 and Z7 builds; verify three-pose selection and guards."""
import hashlib,json,re
from pathlib import Path
A=Path('original');B=Path('evidence')
a=(A/'a.bin').read_bytes();b=(B/'a.bin').read_bytes()
assert hashlib.sha256(a).hexdigest()=='f1b5b9db5010ef62dc71b0e7864cc9458bc5041e0c629577d9ebf35f4eed9e4c'
assert len(a)==len(b)==16384 and a[4096:12288]==b[4096:12288]
def syms(p):return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',p.read_text(),re.M)}
s,t=syms(A/'bank0.sym'),syms(B/'bank0.sym');u,v=syms(A/'bank3.sym'),syms(B/'bank3.sym')
for k in ('RowA','PrepRows','MidEven','MidOdd','RightHingeSeam','LastEven','Sprite0','Sprite1','Sprite2','Sprite3','Sprite4','Sprite5','Sprite6','Sprite7','Sprite8','Sprite9','Sprite10','Sprite11'):
    assert s[k]==t[k],k
assert a[s['PrepRows']-0xf000:s['SpriteLo']-0xf000]==b[t['PrepRows']-0xf000:t['SpriteLo']-0xf000]
for i in (0,1,2,3,4,7,8,9,10,11):
    x=s['Sprite'+str(i)]-0xf000
    assert a[x:x+12]==b[x:x+12]
assert u['SetObject']==v['SetObject'] and u['ResultEnd']==v['ResultEnd']
assert b[0x3000:0x3000+u['ShowMonster']-0xf000]==a[0x3000:0x3000+u['ShowMonster']-0xf000]
assert a[0x3000+u['SetObject']-0xf000:0x3000+u['ResultEnd']-0xf000]==b[0x3000+v['SetObject']-0xf000:0x3000+v['ResultEnd']-0xf000]
cfg=json.loads(Path('fullgame/monster_size.json').read_text())
for i,p in zip(cfg['sprite_ids'],cfg['poses']):
    x=t['Sprite'+str(i)]-0xf000
    assert b[x:x+16]==bytes(x for y in p for x in (y,y))
    for y in range(84):
        for row in range(100):
            off=row-y
            if not 0<=off<16:assert b[x+off]==0
for i in range(13):
    addr=t['Sprite'+str(i)]
    assert b[t['SpriteLo']-0xf000+i]==addr&255 and b[t['SpriteHi']-0xf000+i]==addr>>8
idx=0x3000+v['MonsterGait']-0xf000;assert b[idx:idx+32]==bytes([5]*8+[6]*8+[12]*8+[6]*8)
diff=[i for i in range(len(a)) if a[i]!=b[i]]
print(json.dumps(dict(sha256=hashlib.sha256(b).hexdigest(),changed_bytes=len(diff),offsets=[hex(x) for x in diff],bank1_2_identical=True,kernel_identical=True,third_pose=hex(t['Sprite12']),render_end=hex(t['RenderEnd']),gait=hex(v['MonsterGait'])),indent=2))
