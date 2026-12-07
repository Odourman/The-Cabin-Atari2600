import model as m, json, collections, subprocess, shutil, hashlib, difflib, itertools
from pathlib import Path
D=Path(__file__).parent; F=D/'gfx/source/fullgame'; O=D/'results'; R=m.ROM; S=m.S
p=D/'experiments/edge';p.mkdir(exist_ok=True)
for f in F.iterdir():
 if f.is_file():shutil.copy2(f,p/f.name)
mods={'game.inc':('        ds $F574-*,$EA','''EdgeCheck
        cpx #3
        bne EdgeKeep
        ldy GirlY
        cpy #1
        bne EdgeKeep
        jmp GfxAxeEmpty
EdgeKeep
        jmp SetObject
        ds $F574-*,$EA'''), 'result_data.inc':('        lda AxeType,x\n        jmp SetObject','        lda AxeType,x\n        jmp EdgeCheck')}
patch=''
for fn,(old,new) in mods.items():
 s=(p/fn).read_text();assert s.count(old)==1;t=s.replace(old,new);(p/fn).write_text(t);patch+=''.join(difflib.unified_diff(s.splitlines(True),t.splitlines(True),fromfile='a/fullgame/'+fn,tofile='b/fullgame/'+fn))
(p/'change.patch').write_text(patch)
with (p/'build.log').open('w') as log:subprocess.run([str(D/'kit/kit/bin/dasm'),'prototype.asm','-DBANK=3','-f3','-obank.bin','-lbank.lst','-sbank.sym'],cwd=p,stdout=log,stderr=subprocess.STDOUT,check=True)
b=(p/'bank.bin').read_bytes();assert len(b)==4096
ov={(3,i+0xf000):c for i,(a,c) in enumerate(zip(R[12288:],b)) if a!=c}
assert all(0xf564<=a<0xf574 or S[3]['GfxAxeMaskDone']<=a<S[3]['GfxAxeEmpty'] for _,a in ov)
raw=(D/'gfx/evidence/fixtures.bin').read_bytes();js=json.load(open(D/'gfx/evidence/fixtures.json'));cases=[];h=collections.Counter();sp=collections.Counter()
def select(s,ov):
 c=m.CPU(ov);c.prepare(s,255,63,140);c.pc=S[3]['ObjectSelect'];c.bank=3
 while c.pc!=S[3]['ToLogic'] and c.pc!=S[3]['ToPair']:
  c.step();assert c.cy<3000
 return c
# Compare exact state of selection except intentional render scratch for nine residuals.
for i,j in enumerate(js):
 s=raw[i*117:(i+1)*117]+bytes(11);a=select(s,{});c=select(s,ov)
 h[c.cy-a.cy]+=1
 if bytes(a.mem[128:245])!=bytes(c.mem[128:245]):
  dif=[f'{i+128:02X}' for i,(x,y) in enumerate(zip(a.mem[128:245],c.mem[128:245])) if x!=y]
  assert j['label']=='edge' and j['girl'][1]==1 and j['aim']==3,(j,dif)
  assert a.get('ObjectType')==10 and a.get('ObjectY')==249 and c.get('ObjectType') in (5,6,12)
  assert set(dif)<={'90','9C','9E','BE','E0','E1','E2'},dif
  cases.append(dict(fixture=i,description=j,old_type=a.get('ObjectType'),new_type=c.get('ObjectType'),old_y=a.get('ObjectY'),new_y=c.get('ObjectY'),old_cycles=a.cy,new_cycles=c.cy,changed_ram=dif))
 assert a.sp==c.sp==255
assert len(cases)==9,len(cases)
# General exact row geometry after first-row pipeline clear. Direct selection at all nine x for all y and aims.
base=next(raw[i*117:(i+1)*117]+bytes(11) for i,j in enumerate(js) if j['label']=='edge' and j['aim']==3 and j['girl']==[48,1])
zero=[];n=0;bad=[];maxdelta=0
for x,y,aim in itertools.product((0,1,2,3,48,93,94,95,96),range(89),range(8)):
 s=bytearray(base);s[S[3]['GirlX']-128]=x;s[S[3]['GirlY']-128]=y;s[S[3]['SwingAim']-128]=aim
 a=select(s,{});t=a.get('ObjectType');n+=1
 if t in (7,8,9,10):
  sy=a.get('ObjectY');sy=sy-256 if sy>=248 else sy
  ptr=S[0][f'Sprite{t}'];mask=a.get('ObjectMask');q=[R[ptr-0xf000+((i-1)//2*2+1 if i not in (41,42) else 39)-sy]&mask for i in range(1,100)]
  # signed pointer may legally read padding before the sprite; this is actual ROM, not ideal art.
  if not any(q):zero.append([x,y,aim])
  if aim==3 and y==1 and any(q):bad.append([x,y,aim])
 assert not bad,bad
assert all(q in zero for q in [[x,1,3] for x in (0,1,2,3,48,93,94,95,96)])
# Packing exact pixels: paired source bytes -> nibble stream, expand 2x and reflect.
pack={};orig=0;packed=0;checks=0
for t in (5,6,12):
 ptr=S[0][f'Sprite{t}'];sprite=R[ptr-0xf000:ptr-0xf000+16];assert all(v&~0x3c==0 for v in sprite);assert sprite[::2]==sprite[1::2]
 nib=[v>>2 for v in sprite[::2]];pbytes=bytes(nib[i]<<4|nib[i+1] for i in range(0,8,2));orig+=len(sprite);packed+=len(pbytes)
 decoded=bytes(n<<2 for v in pbytes for n in (v>>4,v&15) for _ in range(2));assert decoded==sprite
 normal=[]
 for v in sprite:
  for reflect in (False,True):
   bits=f'{v:08b}'[::-1] if reflect else f'{v:08b}';wide=''.join(c*2 for c in bits);center=wide[4:12];assert wide[:4]+wide[12:]=='0'*8
   if not reflect:normal.append(int(center,2))
   else:assert center==f'{normal[-1]:08b}'[::-1]
   checks+=1
 pack[str(t)]={'source':sprite.hex(),'packed':pbytes.hex(),'normal_width_shift_plus4':bytes(normal).hex()}
res=dict(edge_cases=cases,selection_cases=len(js),selection_cycle_delta=dict(h),geometric_cases=n,geometric_empty_selected_axe=zero,bank_sha=hashlib.sha256(b).hexdigest(),changed_addresses=[f'{a:04X}' for _,a in ov],packing={'original_bytes':orig,'packed_bytes':packed,'saving_representation_only':orig-packed,'physical_row_reflection_checks':checks,'poses':pack})
(O/'edge_pack.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items() if k!='edge_cases'},indent=2))
