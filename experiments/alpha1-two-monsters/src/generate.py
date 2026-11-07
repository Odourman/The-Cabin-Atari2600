from pathlib import Path
from PIL import Image
import json
import raster

root=Path(__file__).resolve().parents[1]
src=root/'src'

# ---------------------------------------------------------------- RAM map (single source for all banks)
RAM=[('PlayerX',1),('XFrac',1),('PlayerY',1),('YFrac',1),('PrevX',1),('PrevXFrac',1),('PrevY',1),('PrevYFrac',1),
     ('Facing',1),('Direction',1),('GirlPtr',2),('WalkTick',1),
     ('Dead',1),('Tick',1),('AttackDir',1),('Cooldown',1),('Swing',1),('PreviousFire',1),('SwingHit',1),
     ('ObjectPtr',2),('ObjectX',1),('ObjectOfs',1),('RenderPhase',1),('KernelVec',2),
     ('Temp',1),('Temp2',1),('AxeX',1),('AxeY',1),('Rand',1),('Temp3',1),
     ('MonsterX',2),('MonsterY',2),('HP',2),('ChaseDir',2),('DoorTimer',2),('DoorOpen',2),
     ('Speed',2),('SpeedAcc',2),('Stun',2),
     ('DoorPF',9),('MinBin',1),('SecBin',1),('FrameCnt',1),('HudColor',1),('SndA',1),('SndB',1),
     ('TipCol',2),('TipRow',2),('VineDir',2),('GrowTimer',2),('VineRun',2),('CutCell',2),
     ('VineMap',30),('Captured',1),('EscapeCount',1),('Grace',1)]
addr=0x80;ram={}
for name,size in RAM:
    ram[name]=addr;addr+=size
STACK_RESERVE=0x100-addr
assert STACK_RESERVE>=12,STACK_RESERVE
(src/'ram.inc').write_text(''.join(f'{n} = ${a:02X}\n' for n,a in ram.items())+f'RamEnd = ${addr:02X}\n')
DOOR_PF=ram['DoorPF']

# ---------------------------------------------------------------- room raster
HUD_TOP=1;HUD_LINES=15
TOP_END=36;MID_END=154
images=[Image.open(root/'assets/doors'/f'{n}.png').convert('RGB') for n in ('D00_CC','D01_OC','D02_CO','D03_OO')]
palette={rgb:code for code,rgb in raster.PAL.items()}
rows=[];door_cells={}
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
    ramfed={}
    if 87<=y<=104:
        # Door rows: PF1 left, PF1 right and PF2 right come from RAM prepared per door state.
        address=DOOR_PF+(0 if y<91 else 6 if y>=101 else 3)
        ramfed={1:f'${address:04X}',4:f'${address+1:04X}',5:f'${address+2:04X}'}
        encoded=[raster.encode(s) for s in states]
        assert all(all(a[i]==encoded[0][i] for i in (0,2,3)) for a in encoded)
        assert door_cells.setdefault(address,encoded)==encoded,y
        assert {v for v in cells if v is not None}<={0x24}
    else:
        assert all(s==states[0] for s in states)
    if HUD_TOP<=y<HUD_TOP+HUD_LINES:
        assert all(v is None for v in cells),y
    mid=TOP_END<y<=MID_END
    obj=38<=y<=MID_END
    # Cycles left after the last write: loop overhead, bank switch at segment ends, next group's ldx and WSYNC.
    cap=53 if y==TOP_END else 55 if y==MID_END else 59 if mid else 65
    p=raster.plan(cells,y,ramfed,blank_colour=0x24 if y==86 else 0x22,keep_colour=87<=y<=104,
                  cap=cap,start=3 if obj else 0,girl=mid)
    segment='top' if y<=TOP_END else 'mid' if mid else 'bot'
    special=y in (TOP_END,MID_END) or HUD_TOP<=y<HUD_TOP+HUD_LINES
    key=(segment,p,obj,mid and y<MID_END,special and y)
    rows.append((y,key,p))

groups=[]
for y,key,p in rows:
    if groups and groups[-1][1]==key:groups[-1][2]+=1
    else:groups.append([y,key,1,p])

HUD_GLYPHS=['111101101101111','010110010010111','111001111100111','111001111001111','101101111001001',
            '111100111001111','111100111101111','111001001001001','111101111101111','111101111001111']
def glyph(d,r):return [int(b) for b in HUD_GLYPHS[d][r*3:r*3+3]]

def hud_line(line):
    r=line//3
    colon=0x20 if r in (1,3) else 0
    return ['        sta $02','        lda #0','        sta $0D','        sta $0E','        lda HudColor','        sta $08',
            '        ldx MinBin',f'        lda HudMin{r},x','        sta $0F ; c24',f'        lda #${colon:02X}','        nop',
            '        sta $0D ; c31','        ldx SecBin',f'        lda HudSec{r},x','        nop','        nop',
            '        sta $0E ; c45','        lda #0','        nop','        nop','        sta $0F ; c54','        iny']

out={'top':[],'mid':[],'bot':[]}
for number,(y,key,count,p) in enumerate(groups):
    segment,_,obj,prefetch,special=key
    lines=out[segment]
    if HUD_TOP<=y<HUD_TOP+HUD_LINES:
        lines.extend(hud_line(y-HUD_TOP));continue
    lines.extend([f'        ldx #{count}',f'Row{number}','        sta $02'])
    if obj:lines.append('        sta $1C')
    for reg,val,end,delay,source in p:
        lines.extend(raster.pad(delay))
        if source=='(GirlPtr),y':lines.append('        lda (GirlPtr),y')
        elif source:lines.append(f'        lda.w {source}')
        else:lines.append(f'        lda #${val:02X}')
        lines.append(f'        sta ${raster.REG[reg]:02X} ; c{end}')
    lines.append('        iny')
    if prefetch:lines.append('        lda (ObjectPtr),y')
    lines.extend(['        dex',f'        bne Row{number}'])
    if y==TOP_END:lines.append('        jmp (KernelVec)')
    if y==MID_END:lines.append('        jmp ToB2Bottom')
out['bot'].append('        jmp ToB0Overscan')
for segment in out:(src/f'raster_{segment}.inc').write_text('\n'.join(out[segment])+'\n')
(root/'evidence/raster_plan.json').write_text(json.dumps({'groups':[[g[0],g[2],g[3]] for g in groups],'windows':raster.DEADLINE_ROWS},indent=1))

# ---------------------------------------------------------------- HUD tables (bank 2)
hud=[]
for r in range(5):
    mins=[]
    for v in range(100):
        t,o=glyph(v//10,r),glyph(v%10,r)
        mins.append(sum(b<<i for i,b in enumerate(t))|sum(b<<(4+i) for i,b in enumerate(o)))
    secs=[]
    for v in range(60):
        t,o=glyph(v//10,r),glyph(v%10,r)
        secs.append(sum(b<<(7-i) for i,b in enumerate(t))|sum(b<<(3-i) for i,b in enumerate(o)))
    hud+=['        align 128',f'HudMin{r}','        byte '+','.join(map(str,mins)),'        align 128',f'HudSec{r}','        byte '+','.join(map(str,secs))]
(src/'hud.inc').write_text('\n'.join(hud)+'\n')

# ---------------------------------------------------------------- sprites (banks 1 and 3)
def bits(rows):return [int(r.replace('.','0').replace('X','1'),2) for r in rows]
def sprite(side, pose):
    path = root / f'assets/Girl_{side}_{pose}.txt'
    return [int(s, 2) for s in path.read_text().splitlines() if len(s) == 8 and set(s) <= {'0', '1'}]
girl={}
for pose in ('Idle','StepA','StepB'):
    right,left=sprite('R',pose),sprite('L',pose)
    assert len(right)==12 and left==[int(f'{p:08b}'[::-1],2) for p in right]
    girl[pose]=right
girl['Death1']=bits(['........','........','........','........','..XXX...','..XXXX..','..XXXX..','...XX...','.XXXXXX.','XXXXXXXX','.XXXXXX.','..X..X..'])
girl['Death2']=bits(['........','........','........','........','........','........','........','........','.XXX....','XXXXXXXX','XXXXXXX.','.XX.XX..'])
SPRITES={
 'Monster':[60,126,219,255,126,60,126,90,90,102,66,195],
 'Tip':bits(['...XX...','..XXXX..','.XXXXXX.','XXXXXXXX','XXXXXXXX','.XXXXXX.','..XXXX..','...XX...']),
 'AxeH':bits(['.....XX.','....XXXX','....XXXX','XXXXXXXX','XXXXXXXX','....XXXX','....XXXX','.....XX.']),
 'AxeUp':bits(['.XXXXXX.','XXXXXXXX','.XXXXXX.','...XX...','...XX...','...XX...','...XX...','...XX...']),
}
SPRITES['AxeDown']=SPRITES['AxeUp'][::-1]
def page(at0,at128=None):
    b=[0]*256
    b[:len(at0)]=at0
    if at128:b[128:128+len(at128)]=at128
    return b
# Girl poses packed two per page (offsets 0 and 128): girl rows are only drawn on lines 37..154,
# so pose index ranges never reach the other pose in the same page or the carry page.
girl_pages=[page(girl['Idle'],girl['StepA']),page(girl['StepB'],girl['Death1']),page(girl['Death2'])]
POSES=[('Idle',0,0),('StepA',0,128),('StepB',1,0),('Death1',1,128),('Death2',2,0)]
def emit_pages(name,pages):
    l=['        align 256',name]
    for p in pages:
        for i in range(0,256,32):l.append('        byte '+','.join(map(str,p[i:i+32])))
    return l
data=emit_pages('GirlPages',girl_pages)
data+=['        if AXEBANK == 0']
data+=emit_pages('Pair1',[page(SPRITES['Monster'])]*2)+emit_pages('Pair2',[page(SPRITES['Tip'])]*2)
data+=['        else']
data+=emit_pages('Pair1',[page(SPRITES['AxeH'],SPRITES['AxeUp'])]*2)+emit_pages('Pair2',[page(SPRITES['AxeDown'])]*2)
data+=['        endif']
(src/'sprites.inc').write_text('\n'.join(data)+'\n')

# ---------------------------------------------------------------- bank 0 tables
dx,dy,face=[],[],[]
for b in range(16):
    x=int(not b&8)-int(not b&4)
    y=int(not b&2)-int(not b&1)
    magnitude=181 if x and y else 256
    dx.append(x*magnitude);dy.append(y*magnitude)
    face.append(8 if x<0 else 0 if x>0 else 255)
tables=[]
for label,values in [('DXLow',dx),('DXHigh',[v>>8 for v in dx]),('DYLow',dy),('DYHigh',[v>>8 for v in dy]),('FaceTable',face)]:
    tables+=[label,'        byte '+','.join(str(v&255) for v in values)]
tables+=['PoseLo','        byte '+','.join(str(o) for _,_,o in POSES),'PoseHi','        byte '+','.join(f'>(GirlPages+{p*256})' for _,p,_ in POSES)]
for address,encoded in sorted(door_cells.items()):
    for part,index in enumerate((1,4,5)):
        tables+=[f'DoorTable{address-DOOR_PF+part}','        byte '+','.join(str(e[index]) for e in encoded)]
(src/'tables.inc').write_text('\n'.join(tables)+'\n')
