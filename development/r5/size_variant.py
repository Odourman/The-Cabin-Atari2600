"""Reproducible bounded monster size configurations. No extra RAM."""
from pathlib import Path
import json,sys
H=int(sys.argv[1]);scale=int(sys.argv[2]);assert H in (16,20,24) and scale in (1,2)
root=Path(__file__).resolve().parents[2]/'fullgame'
# C1 profile: forward head, neck, short bent arms, separated walking feet.
# Normal-width uses 6-bit union; double-width limits the union to 4 bits.
poses=([[12,12,16,56,52,24,36,66],[12,12,16,56,48,24,40,36]]
       if scale==1 else [[12,12,16,56,52,24,36,36],[12,12,16,56,48,24,40,36]])
rows=[[p[(i*8)//(H//2)] for i in range(H//2)] for p in poses]
# Reflection union, measured color-clock envelope. Stella wide players start
# one color clock later than normal; directed native pixel audit must confirm.
L,R=(1,6) if scale==1 else (5,12)
mx=100-R;my=99-H  # zero delayed P1 row before bottom wood/HUD transition
cfg=dict(MON_HEIGHT=H,MON_SCALE=scale,MON_LEFT=L,MON_RIGHT=R,MON_MAX_X=mx,MON_MAX_Y=my,MON_CENTER_X=(L+R)//2-3,MON_CENTER_Y=(H-12)//2,MON_SPAWN_Y=48-H//2)
(root/'monster_size_config.inc').write_text('; Generated size configuration.\n'+''.join(f'{k} = {v}\n' for k,v in cfg.items()))
for i,p in enumerate(rows,5):
    raw=[x for x in p for _ in range(2)]
    # Sprite5 block retains its old 100-byte length. Sprite6 gets its original
    # 100-byte trailing guard, so Sprite7+ move by H-12 within pre-table slack.
    guard=100-H if i==5 else 100
    (root/f'monster_pose{i}.inc').write_text('        byte '+','.join(f'${x:02X}' for x in raw)+'\n        ds '+str(guard)+',0\n')
info=dict(height=H,scale=scale,opaque_bounds=[L,R],max_x=mx,max_y=my,door_aperture=16,fit=H<=16,poses=rows,config=cfg)
(root/'monster_size.json').write_text(json.dumps(info,indent=2)+'\n')
print(json.dumps(info,indent=2))
