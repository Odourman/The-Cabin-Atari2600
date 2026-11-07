from pathlib import Path
p=Path('/workspace/The-Cabin-Atari2600/experiments/d-p0-door-poc1')
g=p/'src/generate.py';old=g.read_text();sprite=old[old.index('def sprite('):]
new='''from pathlib import Path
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
(root/'src/raster.inc').write_text('\\n'.join(lines)+'\\n')
(root/'evidence/raster_plan.json').write_text(json.dumps({'groups':groups,'windows':raster.DEADLINE_ROWS},indent=2))
'''
g.write_text(new+'\n'+sprite+'''\n# Four independently addressed states in each of three door row bands.
with (root/'src/data.inc').open('a') as f:
    for band,y in enumerate((87,91,101)):
        for part,index in enumerate((1,4,5)):
            values=[raster.encode(s)[index] for s in allcells[y]]
            f.write(f'DoorTable{band*3+part}\\n        byte '+','.join(map(str,values))+'\\n')
''')
a=p/'src/main.asm';t=a.read_text();t=t.replace('WalkPoseFrames = 8','DoorTick = $8E\nDoorState = $8F\nWalkPoseFrames = 8')
t=t.replace('        sta GirlPtr\n        lda #76','        sta GirlPtr\n        sta DoorTick\n        sta DoorState\n'+''.join(f'        lda #{v}\n        sta ${0x90+i:02X}\n' for i,v in enumerate((224,0,30)*3))+'        lda #76',1)
t=t.replace('        ldx #29\nOverscan','        ldx #25\nOverscan')
t=t.replace('FrameComplete\n        jmp Frame','''FrameComplete
        sta $02
        inc DoorTick
        lda DoorTick
        and #63
        bne DoorKeep
        inc DoorState
        lda DoorState
        and #3
        sta DoorState
DoorKeep
        ldx DoorState
'''+''.join('        sta $02\n'+''.join(f'        lda DoorTable{i},x\n        sta ${0x90+i:02X}\n' for i in range(b*3,b*3+3)) for b in range(3))+'''        jmp Frame''')
a.write_text(t)
(p/'build.sh').write_text((p/'build.sh').read_text().replace('TheCabin_Steg3B_NTSC','TheCabin_D_P0_DOOR_POC1_NTSC'))
