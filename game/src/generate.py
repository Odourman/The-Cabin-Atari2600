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
     ('TipId',2),('VineState',2),('GrowTimer',2),('CutTarget',1),
     ('VineMap',27),('Orient',12),('PairIndex',1),('PairBit',1),('NewCell',1),('PartnerId',1),('PairValue',1),('Captured',1),('EscapeCount',1),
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
VINE_COLS=20;VINE_ROW_TOP=[46,54,62,70,78,86,94,102,106,114,122,130,138]
VINE_ROW_END=VINE_ROW_TOP[1:]+[146]
def vine_row(y):
    for r,t in enumerate(VINE_ROW_TOP):
        if t<=y<VINE_ROW_END[r]:return r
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
    # On odd physical lines in the interior, draw the entire shared PF map.
    # Even lines keep the historic cabin/door mask. This is a bounded
    # Venetian Blinds intermediate kernel, not final visual acceptance.
    if vr is not None and y%2:
        cells=[None]*40
        ramfed={}
        if 2<=vr<=10:
            base=ram['VineMap']+3*(vr-2)
            ramfed={1:f'MASK:{base:02X}:3',2:f'ZP:{base+1:02X}',3:f'ZP:{base:02X}',4:f'ZP:{base+2:02X}'}
        else:
            addr=ram['VineMap']+(0 if vr<2 else 24)
            bit=2 if vr in (0,11) else 3
            ramfed={3:f'ROOT:{addr:02X}:{1<<bit}:{4-bit}'}
        extra=(('COLUPF',VINE_GREEN,5,32,None,5),)
    elif vr is not None and 87<=y<=104:
        extra=(('COLUPF',0x24,5,19,None,5),)
    # Missile M1 bridges the black-window opening to the first VineMap row.
    # Root column is 8 (x80..83), centered within black pixels x72..87.
    if y == 25: extra=(('ENAM1',2,55,66,None,5),)
    if y == 45: extra=(('COLUP1',0,52,65,'V3',6),)
    if y == 144: extra=extra+(('COLUP1',0xC6,63,69,None,5),)
    if y == 145: extra=extra+(('ENAM1',2,56,62,None,5),)
    if y == 165: extra=(('ENAM1',0,55,66,None,5),)
    mid=TOP_END<y<=MID_END
    obj=38<=y<=MID_END
    # Cycles left after the last write: loop overhead, bank switch at segment ends, next group's ldx and WSYNC.
    cap=53 if y==TOP_END else 55 if y==MID_END else 66 if y in (45,144) else 59 if mid else 65
    p=raster.plan(cells,y,ramfed,blank_colour=0x24 if y==86 else 0x22,keep_colour=87<=y<=104 or (vr is not None and y%2),
                  cap=cap,start=3 if obj else 0,girl=mid,extra=extra)
    segment='top' if y<=TOP_END else 'mid' if mid else 'bot'
    special=y in (TOP_END,MID_END,45,46,144,145) or HUD_TOP<=y<HUD_TOP+HUD_LINES
    key=(segment,p,obj,mid and y<MID_END,special and y)
    rows.append((y,key,p))

# Group adjacent pairs by both actual instruction schedules.
groups=[]
y=0
while y<192:
    if 46<=y<=144:
        p=rows[y];q=rows[y+1]
        key=('pair',p[1],q[1])
        if groups and groups[-1][1]==key:
            groups[-1][2]+=1
        else:
            groups.append([y,key,1,(p[2],q[2])])
        y+=2
    else:
        _,key,p=rows[y]
        if groups and groups[-1][1]==key:groups[-1][2]+=1
        else:groups.append([y,key,1,p])
        y+=1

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
def emit_line(lines,y,p,obj,prefetch):
    lines.append('        sta $02')
    if obj:lines.append('        sta $1C')
    for reg,val,end,delay,source in p:
        lines.extend(raster.pad(delay))
        if source=='(GirlPtr),y':lines.append('        lda (GirlPtr),y')
        elif source=='REG_A':pass
        elif source=='V3':lines.append('        lda V3')
        elif source and source.startswith('ZP:'):
            lines.append('        lda $'+source.split(':')[1])
        elif source and source.startswith('MASK:'):
            _,addr,mask=source.split(':')
            lines.extend(['        lda $'+addr,'        and #'+mask])
        elif source and source.startswith('ROOT:'):
            _,addr,mask,n=source.split(':')
            lines.extend(['        lda $'+addr,'        and #'+mask]+['        asl']*int(n))
        elif source:lines.append(f'        lda.w {source}')
        else:lines.append(f'        lda #${val:02X}')
        lines.append(f'        sta ${raster.REG[reg]:02X} ; c{end}')
        if y==46 and reg=='PF0' and end<=15:
            lines.append('        sta $1E ; disable root missile')
    lines.append('        iny')
    if prefetch:lines.append('        lda (ObjectPtr),y')
for number,(y,key,count,p) in enumerate(groups):
    if key[0]=='pair':
        lines=out['mid']
        lines.extend([f'        ldx #{count}',f'Row{number}'])
        emit_line(lines,y,p[0],True,True)
        emit_line(lines,y+1,p[1],True,True)
        lines.extend(['        dex',f'        bne Row{number}'])
        continue
    segment,_,obj,prefetch,special=key
    lines=out[segment]
    if HUD_TOP<=y<HUD_TOP+HUD_LINES:
        lines.extend(hud_line(y-HUD_TOP));continue
    lines.extend([f'        ldx #{count}',f'Row{number}'])
    emit_line(lines,y,p,obj,prefetch)
    if y not in (45,):lines.extend(['        dex',f'        bne Row{number}'])
    if y==TOP_END:lines.append('        jmp (KernelVec)')
    if y==MID_END:lines.append('        jmp ToB2Bottom')
out['bot'].append('        jmp ToB0Overscan')
for segment in out:(src/f'raster_{segment}.inc').write_text('\n'.join(out[segment])+'\n')
(root/'evidence/raster_plan.json').write_text(json.dumps({'groups':[[q[0],q[2],q[3]] for q in groups],'windows':raster.DEADLINE_ROWS},indent=1))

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

# Shared G1 floor: all 184 admissible cells, IDs row-major, adjacent ID pairs.
T=VINE_ROW_TOP; E=VINE_ROW_END
CELLS=[(10,0),(10,1)]+[(x,y) for y in range(2,11) for x in range(20)]+[(10,11),(10,12)]
IDS={p:i for i,p in enumerate(CELLS)}
assert len(CELLS)==184
D=((1,0),(-1,0),(0,1),(0,-1))
colbyte=[0 if x<2 or 10<=x<14 else 1 if x<10 else 2 for x in range(20)]
colmask=[2>>x if x<2 else 1<<(x-2) if x<10 else 1<<(x-6) if x<14 else 128>>(x-14) for x in range(20)]
def loc(p):
    x,y=p
    if y<2:return 0,4<<y
    if y>=11:return 24,4<<(y-11)
    return 3*(y-2)+colbyte[x],colmask[x]
assert len(set(map(loc,CELLS)))==184
fb,fm=zip(*map(loc,CELLS))
def emit(tables):
    out=[]
    for label,values in tables:
        out.append(label)
        for i in range(0,len(values),16):out.append('        byte '+','.join(str(v) for v in values[i:i+16]))
    return '\n'.join(out)+'\n'
ft=[('CellByte',list(fb)+[0]),('CellMask',list(fm)+[0])]
for label,(dx,dy) in zip(('Right','Left','Down','Up'),D):
    ft.append(('Nbr'+label,[IDS.get((x+dx,y+dy),184) for x,y in CELLS]+[184]))
(src/'fastcut_tables.inc').write_text(emit(ft))
co=[(x-40)//4 if 40<=x<120 else 255 for x in range(160)]
ro=[vine_row(y) if vine_row(y) is not None else 255 for y in range(160)]
vt=[('ColOfX',co),('RowOfY',ro),('ColByte',colbyte),('ColMask',colmask),('RowBase',[0,0]+[3*i for i in range(9)]+[24,24]),('RowId',[0,1]+[2+20*i for i in range(9)]+[182,183]),('RootMask',[4,8]+[0]*9+[4,8]),('RowTopB2',T),('RowEndB2',E)]
masks=[[],[],[]];rootok=[];starts=[];ends=[]
for d,(dx,dy) in enumerate(D):
    for x in range(20):
        lo=x-(0 if dx==1 else 3);hi=x+(0 if dx==-1 else 3)
        m=[0,0,0]
        for c0 in range(max(0,lo),min(19,hi)+1):m[colbyte[c0]]|=colmask[c0]
        for i in range(3):masks[i].append(m[i])
        rootok.append(int(lo<=10<=hi))
    for y in range(13):
        lo=T[y]-(0 if dy==1 else 16);hi=E[y]+(0 if dy==-1 else 16)
        hits=[i for i in range(13) if T[i]<hi and E[i]>lo]
        starts.append(min(hits));ends.append(max(hits)+1)
vt += [('ClearMask'+str(i),masks[i]) for i in range(3)]
vt += [('ClearRootOK',rootok),('ClearStartRow',starts),('ClearEndRow',ends),('ClearMaskBase',[0,20,40,60]),('ClearRowBase',[0,13,26,39])]
(src/'vinetables.inc').write_text(emit(vt))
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
