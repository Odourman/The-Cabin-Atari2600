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
    plan=tuple(plan)+(('PREFETCH',0,0,0,None),) if 37<=y<=153 else tuple(plan)
    if groups and groups[-1][2]==plan:
        groups[-1][1]+=1
    else:
        groups.append([y,1,plan])

lines=[]
for number,(y,count,plan) in enumerate(groups):
    lines.extend([f'        ldx #{count}',f'Row{number}'])
    if any(task[0]=='OBJECT' for task in plan):
        lines.extend(['        bit RenderMode',f'        bmi AxeLine{number}','        sta $02','        sta $1C',f'        jmp Pixels{number}',f'AxeLine{number}','        sta $02','        sta $1D',f'        jmp Pixels{number}'])
    else: lines.append('        sta $02')
    lines.append(f'Pixels{number}')
    for reg,val,end,delay,addr in plan:
        if reg in ('PREFETCH','OBJECT'): continue
        lines.extend(raster.pad(delay))
        source=addr if addr else f'#${val:02X}'
        lines.extend(([f'        lda {source}'] if reg!='OBJECT' else [])+[(f'        sta ObjectReg ; c{end}' if reg=='OBJECT' else f'        sta ${raster.REG[reg]:02X} ; c{end}')])
    lines.append('        iny')
    if any(task[0]=='PREFETCH' for task in plan): lines.append('        lda (ObjectPtr),y')
    lines.extend(['        dex',f'        bne Row{number}'])
(root/'src/raster.inc').write_text('\n'.join(lines)+'\n')
(root/'evidence/raster_plan.json').write_text(json.dumps({'groups':groups,'windows':raster.DEADLINE_ROWS},indent=2))

def sprite(side, pose):
    path = root / f'assets/Girl_{side}_{pose}.txt'
    return [int(s, 2) for s in path.read_text().splitlines() if len(s) == 8 and set(s) <= {'0', '1'}]

data = []
for pose in ('Idle', 'StepA', 'StepB'):
    right, left = sprite('R', pose), sprite('L', pose)
    assert len(right) == 12 and left == [int(f'{p:08b}'[::-1], 2) for p in right]
    data.extend(['        align 256', 'Girl' + pose, '        byte ' + ','.join(map(str, right)), '        ds 244,0'])
dx,dy,face=[],[],[]
for bits in range(16):
    x=int(not bits&8)-int(not bits&4)
    y=int(not bits&2)-int(not bits&1)
    magnitude=181 if x and y else 256
    dx.append(x*magnitude)
    dy.append(y*magnitude)
    face.append(8 if x<0 else 0 if x>0 else 255)
for label,values in [('DXLow',dx),('DXHigh',[v>>8 for v in dx]),('DYLow',dy),('DYHigh',[v>>8 for v in dy]),('FaceTable',face)]:
    data.extend([label,'        byte '+','.join(str(v&255) for v in values)])
data=data[12:]+data[:12]
(root/'src/data.inc').write_text('\n'.join(data)+'\n')


text=(root/'src/data.inc').read_text()
pos=text.index('        align 256')
(root/'src/tables.inc').write_text(text[:pos])
(root/'src/renderdata.inc').write_text(text[pos:])
with (root/'src/renderdata.inc').open('a') as f:
    for name,values in [('MonsterData',[60,126,219,255,126,60,126,90,90,102,66,195]),('AxeData',[2]*8)]:
        f.write('        align 256\n'+name+'\n')
        for repeat in range(2):f.write('        byte '+','.join(map(str,values))+'\n        ds '+str(256-len(values))+',0\n')
