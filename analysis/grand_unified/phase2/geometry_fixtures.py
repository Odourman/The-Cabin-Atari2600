from pathlib import Path
import itertools,json
D=Path(__file__).resolve().parent;G=D/'cp1/gfx/evidence';j=json.loads((G/'fixtures.json').read_text());raw=(G/'fixtures.bin').read_bytes();k=next(i for i,v in enumerate(j) if v['label']=='edge' and v['girl']==[48,1] and v['aim']==3);seed=bytearray(raw[k*117:(k+1)*117]);assert seed[0x90-128]==1 and seed[0xb8-128]==0 and seed[0xdd-128]==6;out=D/'geometry';out.mkdir(exist_ok=True)
# Every legal origin; phase1 is a full native geometry pass; phases2..6 can be tested independently.
for aim in range(8):
 for phase in range(1,7):
  p=out/f'a{aim}_s{phase}.bin';b=bytearray();
  for y,x in itertools.product(range(89),range(97)):
   s=bytearray(seed);s[0x8c-128]=x;s[0x8d-128]=y;s[0x99-128]=aim;s[0x97-128]=aim;s[0xdd-128]=phase;b.extend(s)
  assert len(b)==8633*117;p.write_bytes(b)
print('48 independent shards, 414384 geometry/phase states')
