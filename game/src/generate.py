from pathlib import Path
from PIL import Image
import json
import raster

root=Path(__file__).resolve().parents[1]
src=root/'src'

# ---------------------------------------------------------------- RAM map (single source for all banks)
RAM=[('PlayerX',1),('XFrac',1),('PlayerY',1),('YFrac',1),
     ('Facing',1),('Direction',1),('GirlPtr',2),('WalkTick',1),('PosePhase',1),
     ('Dead',1),('Tick',1),('AttackDir',1),('Cooldown',1),('Swing',1),('PreviousFire',1),('SwingHit',1),
     ('ObjectPtr',2),('ObjectX',1),('ObjectOfs',1),('RenderPhase',1),('KernelVec',2),
     ('Temp',1),('Temp2',1),('AxeX',1),('AxeY',1),('Rand',1),('Temp3',1),
     ('MonsterX',2),('MonsterY',2),('HP',2),('ChaseDir',2),('DoorTimer',2),('DoorOpen',2),
     ('Speed',2),('SpeedAcc',2),('Stun',2),
     ('MinBin',1),('SecBin',1),('FrameCnt',1),('HudColor',1),('SndA',1),('SndB',1),
     ('TipCol',2),('TipRow',2),('VineDir',2),('GrowTimer',2),('VineRun',2),('CutCell',2),
     ('VineMap',30),('Captured',1),('EscapeCount',1),
     ('MonsterBlock',2),('GirlBlock',1),('KnockM',2),('V1',1),('V2',1),('V3',1)]
addr=0x80;ram={}
for name,size in RAM:
    ram[name]=addr;addr+=size
# Scratch aliases: previous coordinates expire before VineLogic; ObjectOfs expires
# when ObjectPtr is computed, and is regenerated during overscan RenderStart.
for alias,target in [('PrevX','Temp2'),('PrevXFrac','Temp'),('PrevY','V1'),('PrevYFrac','Temp3'),('V0','ObjectOfs')]:
    ram[alias]=ram[target]
# Axe coordinates expire after vine attack processing; the following scratch
# bytes expire after collision masks. Door cache is rebuilt after VineLogic.
for i,target in enumerate(('AxeX','AxeY','Temp','Temp2','Temp3')):
    ram['DoorPF'+str(i)]=ram[target]
STACK_RESERVE=0x100-addr
assert STACK_RESERVE>=8,STACK_RESERVE
(src/'ram.inc').write_text(''.join(f'{n} = ${a:02X}\n' for n,a in ram.items())+f'RamEnd = ${addr:02X}\n')
DOOR_PF=0  # virtual door table index only

# ---------------------------------------------------------------- room raster
HUD_TOP=1;HUD_LINES=15
# Vine grid: 14 columns (PF cells 12..25, x 48..103), rows of 8 lines.
# Map rows 0..4 cover lines 46..85 (top vine), rows 5..9 lines 106..145 (bottom vine).
VINE_COLS=14;VINE_ROW_TOP=[46,54,62,70,78,106,114,122,130,138]
def vine_row(y):
    for r,t in enumerate(VINE_ROW_TOP):
        if t<=y<t+8:return r
    return None
VINE_GREEN=0xC6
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
        mapping=[ram['DoorPF0'],ram['DoorPF1'],ram['DoorPF2'],ram['DoorPF0'],ram['GirlPtr'],ram['DoorPF3'],ram['DoorPF4'],ram['GirlPtr'],ram['DoorPF3']]
        ramfed={reg:f'${mapping[address-DOOR_PF+i]:04X}' for i,reg in enumerate((1,4,5))}
        encoded=[raster.encode(s) for s in states]
        assert all(all(a[i]==encoded[0][i] for i in (0,2,3)) for a in encoded)
        assert door_cells.setdefault(address,encoded)==encoded,y
        assert {v for v in cells if v is not None}<={0x24}
    else:
        assert all(s==states[0] for s in states)
    if HUD_TOP<=y<HUD_TOP+HUD_LINES:
        assert all(v is None for v in cells),y
    vr=vine_row(y)
    extra=()
    if vr is not None:
        # Vine rows: PF2L, PF0R and PF1R come from the vine bitmap; COLUPF goes green for the
        # vine columns and back to wall brown before the right wall.
        assert all(v is None for v in cells[12:32]) and {v for v in cells if v is not None}<={0x22},y
        base=ram['VineMap']+3*vr
        ramfed={2:f'${base:04X}',3:f'${base+1:04X}',4:f'${base+2:04X}'}
        extra=(('COLUPF',VINE_GREEN,34,38,None,5),('COLUPF2',0x22,58,59,None,5))
    # Missile M1 bridges the black-window opening to the first VineMap row.
    # Root column is 8 (x80..83), centered within black pixels x72..87.
    if y == 25: extra=(('ENAM1',2,55,66,None,5),)
    if y == 45: extra=(('COLUP1',0,52,65,'V3',6),)
    if y == 144: extra=(('COLUP1',0xC6,63,69,None,5),)
    if y == 145: extra=(('ENAM1',2,56,72,None,5),)
    if y == 165: extra=(('ENAM1',0,55,66,None,5),)
    mid=TOP_END<y<=MID_END
    obj=38<=y<=MID_END
    # Cycles left after the last write: loop overhead, bank switch at segment ends, next group's ldx and WSYNC.
    cap=53 if y==TOP_END else 55 if y==MID_END else 72 if y==45 else 69 if y==144 else 59 if mid else 65
    p=raster.plan(cells,y,ramfed,blank_colour=0x24 if y==86 else 0x22,keep_colour=87<=y<=104 or vr is not None,
                  cap=cap,start=3 if obj else 0,girl=mid,extra=extra)
    segment='top' if y<=TOP_END else 'mid' if mid else 'bot'
    special=y in (TOP_END,MID_END,46,144) or HUD_TOP<=y<HUD_TOP+HUD_LINES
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
        elif source=='REG_A':pass
        elif source=='V3':lines.append('        lda V3')
        elif source and y==46 and source in tuple(f'${ram["VineMap"]+i:04X}' for i in range(3)):
            lines.append(f'        lda {source}')  # save three zero-page load cycles for M1 off
        elif source:lines.append(f'        lda.w {source}')
        else:lines.append(f'        lda #${val:02X}')
        lines.append(f'        sta ${raster.REG[reg]:02X} ; c{end}')
        if y == 46 and reg == 'PF0' and end<=15:
            # A is the PF0 value with D1 clear; switch off the top missile before vine body.
            lines.append('        sta $1E ; M1 off, A & 2 = 0')
    lines.append('        iny')
    if prefetch:lines.append('        lda (ObjectPtr),y')
    if y in (45,46,144):
        pass  # one-line split; next group reloads X, save critical raster cycles
    else:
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
    # Not page-aligned: a page-crossing cycle only delays the clock-line writes, which have slack.
    hud+=[f'HudMin{r}','        byte '+','.join(map(str,mins)),f'HudSec{r}','        byte '+','.join(map(str,secs))]
(src/'hud.inc').write_text('\n'.join(hud)+'\n')

# ---------------------------------------------------------------- vine tables (bank 2)
# Indexed by pixel; callers stay below 160 (x up to PlayerX+8, y up to PlayerY+12).
col_of_x=[(x-48)//4 if 48<=x<48+4*VINE_COLS else 255 for x in range(160)]
row_of_y=[vine_row(y) if vine_row(y) is not None else 255 for y in range(160)]
col_byte=[0 if c<8 else 1 if c<12 else 2 for c in range(VINE_COLS)]
col_mask=[1<<c if c<8 else 1<<(c-8+4) if c<12 else 0x80>>(c-12) for c in range(VINE_COLS)]
vt=['ColOfX','        byte '+','.join(map(str,col_of_x[:80])),'        byte '+','.join(map(str,col_of_x[80:])),
    'RowOfY','        byte '+','.join(map(str,row_of_y[:80])),'        byte '+','.join(map(str,row_of_y[80:])),
    'ColByte','        byte '+','.join(map(str,col_byte)),'ColMask','        byte '+','.join(map(str,col_mask)),
    'Row3','        byte '+','.join(str(3*r) for r in range(10)),'RowTopB2','        byte '+','.join(map(str,VINE_ROW_TOP))]
# Constant raw PF masks for each candidate column and growth direction.
# These replace repeated 19-20 TestCell subroutine calls per candidate.
mask_rows=[[],[],[]]
for direction in range(4):
    cols=range(0,4) if direction==0 else range(-3,1) if direction==1 else range(-3,4)
    for candidate in range(VINE_COLS):
        masks=[0,0,0]
        for dc in cols:
            c=candidate+dc
            if 0<=c<VINE_COLS:
                masks[col_byte[c]]|=col_mask[c]
        for i in range(3):mask_rows[i].append(masks[i])
vt+=['ClearStartRow','        byte 254,254,0,254',
     'ClearEndRow','        byte 3,3,3,1',
     'ClearMaskBase','        byte 0,14,28,42']
for i,values in enumerate(mask_rows):
    assert len(values)==56
    vt +=[f'ClearMask{i}','        byte '+','.join(str(x) for x in values)]
# Bank 0 direct page-aligned lookup tables, invalid packed IDs have zero mask.
fb=[]; fm=[]
for i in range(256):
    row,col=divmod(i,16)
    valid=row<10 and col<14
    fb.append(row*3+col_byte[col] if valid else 0)
    fm.append(col_mask[col] if valid else 0)
ft=[]
for label,values in [('FastByte',fb),('FastMask',fm),('FastClear',[255^m for m in fm])]:
    ft+=['        align 256',label]
    for off in range(0,256,16):ft.append('        byte '+','.join(map(str,values[off:off+16])))
(src/'fastcut_tables.inc').write_text('\n'.join(ft)+'\n')
(src/'vinetables.inc').write_text('\n'.join(vt)+'\n')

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
# One girl pose per page at offset 0: (GirlPtr),y then never crosses a page, which the
# fully packed vine rows rely on (no spare cycle for a page-crossing penalty).
POSE_NAMES=['Idle','StepA','StepB','Death1','Death2']
# 118-line visible actor band: relative Y range -97..108. The other pose
# at +128 or -128 cannot be sampled by any legal PlayerY (46..134).
# Keep GirlPtr low=0, toggle Y phase; adjust ObjectPtr low by the same XOR.
girl_pages=[page(girl['Idle'],girl['StepA']),page(girl['StepB'],girl['Death1']),page(girl['Death2'])]
POSES=[(n,i//2,128*(i%2)) for i,n in enumerate(POSE_NAMES)]
for py in range(46,135):
    for i,n in enumerate(POSE_NAMES):
        for y in range(37,155):
            expected=girl[n][y-py] if 0<=y-py<12 else 0
            assert girl_pages[i//2][((y-py)+128*(i%2))&255]==expected,(py,n,y)
def emit_pages(name,pages):
    l=['        align 256',name]
    for p in pages:
        for i in range(0,256,32):l.append('        byte '+','.join(map(str,p[i:i+32])))
    return l
# Bank 1 (monster/tip frames): all five girl poses, then monster at offset 0 and tip bud at 128.
# Bank 3 (axe frames, never used after death): the three living poses, then the axe pairs.
# Sprite pairs are two identical pages because ObjectPtr + Y may carry into the next page.
data=['        if AXEBANK == 0']
data+=emit_pages('GirlPages',girl_pages)
data+=emit_pages('MonsterPair',[page(SPRITES['Monster'],SPRITES['Tip'])]*2)
data+=['        else']
data+=emit_pages('GirlPages',girl_pages[:2])
data+=emit_pages('AxePair1',[page(SPRITES['AxeH'],SPRITES['AxeUp'])]*2)+emit_pages('AxePair2',[page(SPRITES['AxeDown'])]*2)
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
tables+=['RowTop','        byte '+','.join(map(str,VINE_ROW_TOP))]
tables+=['PoseLo','        byte '+','.join(str(o) for _,_,o in POSES),'PoseHi','        byte '+','.join(f'>(GirlPages+{p*256})' for _,p,_ in POSES)]
for address,encoded in sorted(door_cells.items()):
    for part,index in enumerate((1,4,5)):
        tables+=[f'DoorTable{address-DOOR_PF+part}','        byte '+','.join(str(e[index]) for e in encoded)]
(src/'tables.inc').write_text('\n'.join(tables)+'\n')
