from pathlib import Path
from PIL import Image
import json
import raster

root=Path(__file__).resolve().parents[1]
DOOR_PF=0xB0
images=[Image.open(root/'assets/doors'/f'{n}.png').convert('RGB') for n in ('D00_CC','D01_OC','D02_CO','D03_OO')]
palette={rgb:code for code,rgb in raster.PAL.items()}
groups=[]
door_cells={}
for y in range(192):
    states=[]
    for image in images:
        cells=[]
        for x in range(0,160,4):
            colors={palette[image.getpixel((x+i,y))] for i in range(4)}
            assert len(colors)==1
            code=colors.pop()
            cells.append(None if code in (0,0x2a) else code)
        states.append(cells)
    cells=[]
    for x in range(40):
        values={s[x] for s in states}-{None}
        assert len(values)<=1
        cells.append(next(iter(values)) if values else None)
    eventmap={}
    if 87<=y<=104:
        # Door rows: PF1 left, PF1 right and PF2 right come from RAM prepared per door state.
        slot='upper' if y<91 else 'lower' if y>=101 else 'pre_tip' if y<94 else 'middle'
        address=DOOR_PF+(0 if y<91 else 6 if y>=101 else 3)
        eventmap={slot+suffix:f'${address+i:04X}' for i,suffix in enumerate(('_L','_R','_P2R'))}
        encoded=[raster.encode(s) for s in states]
        assert all(all(a[i]==encoded[0][i] for i in (0,2,3)) for a in encoded)
        assert door_cells.setdefault(address,encoded)==encoded,y
    else:
        assert all(s==states[0] for s in states)
    door_colours={v for v in cells if v is not None} if 87<=y<=104 else set()
    assert door_colours<={0x24}
    # Blank rows 85-86 preload the door colour so door rows can skip COLUPF.
    plan=raster.plan(cells,y,'A',eventmap,blank_colour=0x24 if y in (85,86) else 0x22,keep_colour=87<=y<=104)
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
        opcode='lda.w' if addr and addr.startswith('$') else 'lda'
        lines.extend(([f'        {opcode} {source}'] if reg!='OBJECT' else [])+[(f'        sta ObjectReg ; c{end}' if reg=='OBJECT' else f'        sta ${raster.REG[reg]:02X} ; c{end}')])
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

with (root/'src/tables.inc').open('a') as f:
    for address,encoded in sorted(door_cells.items()):
        for part,index in enumerate((1,4,5)):
            f.write(f'DoorTable{address-DOOR_PF+part}\n        byte '+','.join(str(e[index]) for e in encoded)+'\n')
