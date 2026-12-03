"""Native build already completed using checked-in Z6. Derive and verify references without changing source."""
from pathlib import Path
import hashlib,json,shutil
A=Path('original/base.bin').read_bytes()
assert hashlib.sha256(A).hexdigest()=='b25a51763ea327c283b86261545b18e341b179a0b59087a3da99924a2249a99d'
poses=json.loads(Path('development/zombie/poses.json').read_text())
poses['Z6']=[['0C','0C','10','3C','30','28','24','24'],['0C','0C','10','3C','30','18','28','0C']]
hashes={'A2':'b25a51763ea327c283b86261545b18e341b179a0b59087a3da99924a2249a99d','Z1':'849dea202dad0fe2b59dfec2276d01f604aa4a25b1a7b949d39c59fa3c24add8','Z5':'4b28535aae5b05d6158b5964c83e2f3bdddb791217b24dd5851774876b978ef1','Z6':'f1b5b9db5010ef62dc71b0e7864cc9458bc5041e0c629577d9ebf35f4eed9e4c'}
data={};roms={}
for k in hashes:
    b=bytearray(A)
    for off,p in zip([0x6c3,0x727],poses[k]):
        b[off:off+16]=bytes(int(x,16) for x in p for _ in range(2))
    b=bytes(b);assert hashlib.sha256(b).hexdigest()==hashes[k]
    roms[k]=b
    d=Path('evidence/geometry')/k;d.mkdir(parents=True,exist_ok=True)
    (d/'TheCabin_NTSC_F6.bin').write_bytes(b)
    (d/'fullgame/build').mkdir(parents=True,exist_ok=True)
    shutil.copy('fullgame/build/bank0.sym',d/'fullgame/build/bank0.sym')
    cfg=json.loads(Path('fullgame/monster_size.json').read_text());cfg['poses']=[[int(x,16) for x in p] for p in poses[k]]
    (d/'monster_size.json').write_text(json.dumps(cfg,indent=2))
    data[k]={'sha256':hashes[k],'bitmap':poses[k]}
assert roms['Z6']==Path('evidence/a.bin').read_bytes()
assert len(roms['Z6'])==16384
assert poses['Z6']==[a[:4]+b[4:] for a,b in zip(poses['Z5'],poses['Z1'])]
delta={k:[i for i,(a,b) in enumerate(zip(roms[k],roms['Z6'])) if a!=b] for k in ('A2','Z1','Z5')}
assert [len(delta[k]) for k in ('A2','Z1','Z5')]==[10,16,6]
Path('evidence/geometry/builds.json').write_text(json.dumps(data,indent=2))
print(json.dumps({'hashes':hashes,'z6_poses':poses['Z6'],'offsets':delta,'size':16384,'area':[sum(int(x,16).bit_count()*4 for x in p) for p in poses['Z6']]},indent=2))
