"""Three bounded sprite-only zombie variants from pinned A2. No size/logic changes."""
import json,sys
from pathlib import Path
P={
'Z1':[[24,12,60,48,24,40,36,36],[24,12,60,48,24,24,40,36]],
'Z2':[[24,12,28,48,48,36,36,44],[24,12,28,48,48,24,40,36]],
'Z3':[[24,12,60,48,48,36,36,44],[24,12,60,48,48,24,36,40]],
'Z4':[[12,12,16,60,24,36,36,44],[12,12,16,60,24,40,36,48]]}
root=Path('fullgame');cfg=json.loads((root/'monster_size.json').read_text())
assert cfg['height']==16 and cfg['scale']==2 and cfg['opaque_bounds']==[5,12]
p=P[sys.argv[1]];assert p[0][:5]==p[1][:5]
for i,r in enumerate(p,5):
    assert len(r)==8 and all(v and not(v&~60) for v in r)
    assert (sum(v.bit_count() for v in r)>=17) and any(v&32 for v in r) and any(v&4 for v in r)
    raw=[v for v in r for _ in range(2)]
    (root/f'monster_pose{i}.inc').write_text('        byte '+','.join(f'${v:02X}' for v in raw)+'\n        ds '+str(84 if i==5 else 100)+',0\n')
cfg['poses']=p;(root/'monster_size.json').write_text(json.dumps(cfg,indent=2)+'\n')
print(json.dumps({'variant':sys.argv[1],'poses':p,'area':[4*sum(v.bit_count() for v in r) for r in p]},indent=2))
