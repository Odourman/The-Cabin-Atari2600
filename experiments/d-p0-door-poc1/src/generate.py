from pathlib import Path
from PIL import Image
import json
import raster
root=Path(__file__).resolve().parents[1]
images=[Image.open(root/'reference-candidates/door_originals'/n).convert('RGB') for n in ('D00_CC.png','D01_OC.png','D02_CO.png','D03_OO.png')]
palette={rgb:code for code,rgb in raster.PAL.items()}
groups=[]
allcells=[]
for y in range(192):
    states=[]
    for image in images:
        cells=[]
        for x in range(0,160,4):
            colors={palette[image.getpixel((x+i,y))] for i in range(4)}
            assert len(colors)==1
            code=colors.pop();cells.append(None if code in (0,0x2a) else code)
        states.append(cells)
    allcells.append(states)
    cells=[]
    for x in range(40):
        values={s[x] for s in states}-{None}
        assert len(values)<=1
        cells.append(next(iter(values)) if values else None)
    eventmap={}
    if 87<=y<=104:
        slot='upper' if y<91 else 'lower' if y>=101 else 'pre_tip' if y<94 else 'middle'
        address=0x90 if y<91 else 0x96 if y>=101 else 0x93
        eventmap={slot+suffix:f'${address+i:04X}' for i,suffix in enumerate(('_L','_R','_P2R'))}
        # Only these three registers differ among the frozen four states.
        encoded=[raster.encode(s) for s in states]
        assert all(all(a[i]==encoded[0][i] for i in (0,2,3)) for a in encoded)
    plan=raster.plan(cells,y,'A',eventmap)
    if groups and groups[-1][2]==plan:groups[-1][1]+=1
    else:groups.append([y,1,plan])
lines=[]
for number,(y,count,plan) in enumerate(groups):
    lines += [f'        ldx #{count}',f'Row{number}','        sta $02',f'Pixels{number}']
    for reg,val,end,delay,addr in plan:
        lines.extend(raster.pad(delay))
        opcode='lda.w' if addr and addr.startswith('$') else 'lda'
        lines += [f'        {opcode} {addr if addr else f"#${val:02X}"}',f'        sta ${raster.REG[reg]:02X} ; planned c{end}']
    lines += ['        iny','        dex',f'        bne Row{number}']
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
(root/'src/data.inc').write_text('\n'.join(data)+'\n')

# Four independently addressed states in each of three door row bands.
with (root/'src/data.inc').open('a') as f:
    for band,y in enumerate((87,91,101)):
        for part,index in enumerate((1,4,5)):
            values=[raster.encode(s)[index] for s in allcells[y]]
            f.write(f'DoorTable{band*3+part}\n        byte '+','.join(map(str,values))+'\n')
