from pathlib import Path
from PIL import Image
import json
import raster

root=Path(__file__).resolve().parents[1]
image=Image.open(root/'assets/D00_CC_160x192.png').convert('RGB')
palette={rgb:code for code,rgb in raster.PAL.items()}
groups=[]
for y in range(192):
    cells=[]
    for x in range(0,160,4):
        colors={palette[image.getpixel((x+i,y))] for i in range(4)}
        assert len(colors)==1
        code=colors.pop()
        cells.append(None if code in (0,0x2a) else code)
    plan=raster.plan(cells,y,'A',{})
    if groups and groups[-1][2]==plan:
        groups[-1][1]+=1
    else:
        groups.append([y,1,plan])

lines=[]
for number,(y,count,plan) in enumerate(groups):
    lines.extend([f'        ldx #{count}',f'Row{number}','        sta $02',f'Pixels{number}'])
    for reg,val,end,delay,addr in plan:
        lines.extend(raster.pad(delay))
        source=addr if addr else f'#${val:02X}'
        lines.extend([f'        lda {source}',f'        sta ${raster.REG[reg]:02X} ; c{end}'])
    lines.extend(['        iny','        dex',f'        bne Row{number}'])
(root/'src/raster.inc').write_text('\n'.join(lines)+'\n')
(root/'evidence/raster_plan.json').write_text(json.dumps({'groups':groups,'windows':raster.DEADLINE_ROWS},indent=2))

def sprite(side):
    return [int(s,2) for s in (root/f'assets/Girl_{side}_Idle.txt').read_text().splitlines() if len(s)==8 and set(s)<=set('01')]
right,left=sprite('R'),sprite('L')
assert len(right)==12 and left==[int(f'{p:08b}'[::-1],2) for p in right]
dx,dy,face=[],[],[]
for bits in range(16):
    x=int(not bits&8)-int(not bits&4)
    y=int(not bits&2)-int(not bits&1)
    magnitude=181 if x and y else 256
    dx.append(x*magnitude)
    dy.append(y*magnitude)
    face.append(8 if x<0 else 0 if x>0 else 255)
data=['        align 256','Girl','        byte '+','.join(str(p) for p in right),'        ds 244,0']
for label,values in [('DXLow',dx),('DXHigh',[v>>8 for v in dx]),('DYLow',dy),('DYHigh',[v>>8 for v in dy]),('FaceTable',face)]:
    data.extend([label,'        byte '+','.join(str(v&255) for v in values)])
(root/'src/data.inc').write_text('\n'.join(data)+'\n')
