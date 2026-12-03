import pathlib,sys,json,struct,gzip,re,collections
import numpy as np
P=pathlib.Path
def telemetry(p):
 return {int(n):(int(sc),bytes.fromhex(h)) for _,n,sc,h in (l.split(',') for l in p.read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
def sym(p):return {m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',p.read_text(),re.M)}
mode=sys.argv[1]
if mode=='make':
 D=P('fixtures');D.mkdir(exist_ok=True)
 A=telemetry(P('failed/natural/tia.log'))
 # Whole exact archived RAM states preceding A's failure, including history.
 rows=[];data=[]
 def add(b,tag):
  data.append(bytes(b[:117]));rows.append({'frame':10+len(data),'tag':tag,'ram':bytes(b[:117]).hex()})
 for n in range(11355,11380):add(A[n-1][1],f'A-frame-{n}')
 for n in range(11,14):add(A[n-1][1],f'control-{n}')
 # Intentional diagnostic overlap. Full valid initialized state, no production changes.
 seed=bytearray(A[50][1])
 for phase in range(4):
  for flip in range(2):
   for slot in range(2):
    for pos in [(48,40),(41,39),(48,42),(40,28),(45,34),(72,40)]:
     b=bytearray(seed)
     for a,v in {0x8c:48,0x8d:40,0x90:255 if slot==0 else 0,0x96:phase*8,0xc0:1,0xc1:0,0xc5:0,0xc6:0,0xcb:255,0xcc:255,0xcf:0,0xd0:0,0xd1:0,0xd2:0,0xd3:0,0xd4:0,0xdb:8*flip,0xdc:phase&1,0xdd:0,0x88:255,0x89:255}.items():b[a-128]=v
     for a,v in {0xc5:2,0xb2:2,0xc7:pos[0],0xc9:pos[1],0xd5:flip}.items():b[a-128+slot]=v
     add(b,f'positive-search-p{phase}-f{flip}-s{slot}-{pos}')
 (D/'fixture-ram.bin').write_bytes(b''.join(data));(D/'fixtures.json').write_text(json.dumps(rows,indent=2));(D/'count').write_text(str(len(rows)))
else:
 D=P(sys.argv[2]);rows=json.loads(P('fixtures/fixtures.json').read_text());T=telemetry(D/'tia.log');S=sym(D/'bank0.sym');rom=(D/'TheCabin_NTSC_F6.bin').read_bytes()
 L={int(n):(int(st),int(fresh),int(bits)) for _,n,st,fresh,bits in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_CLATCH,'))}
 fixtures={x['frame']:x for x in rows};report=[];count=collections.Counter()
 with gzip.open(D/'p1-mask.gz','rb') as f:
  for n in range(1,max(fixtures)+1):
   idx=struct.unpack('<Q',f.read(8))[0];raw=f.read(51200);assert idx==n and len(raw)==51200
   if n not in fixtures:continue
   row=fixtures[n];p=bytes.fromhex(row['ram']);v=lambda a:p[a-128]
   mask=np.frombuffer(raw,np.uint8).reshape(320,160).astype(bool)
   fresh=L[n][1];sticky=L[n][0];count['fixture_frames']+=1
   outside=int(mask[:78].sum()+mask[178:].sum()+mask[78:178,:28].sum()+mask[78:178,132:].sum())
   md=(v(0x90)+1)&255;sw=v(0xdd)
   slot=(md>>1 if sw else md)&1
   if not v(0xc5+slot):slot^=1
   monster=not (sw and md&1) and v(0xc5+slot)>0 and v(0xc1)<72
   overlap=None
   if monster and v(0xc1)==0:
    pose=1+((v(0x96)>>3)&1) if v(0xdc) else 0
    off=S['Sprite'+str(pose)]-0xf000
    bm=np.array([[bool(z&(128>>i)) for i in range(8)] for z in rom[off:off+12]],bool)
    if v(0xdb)&8:bm=bm[:,::-1]
    x,y=v(0x8c)+31,v(0x8d)+78
    overlap=bool(np.any(mask[y:y+12,x:x+8]&bm))
    count['positive']+=overlap;count['negative']+=not overlap;count['mismatch']+=overlap!=bool(fresh)
   count['non262']+=T[n][0]!=262
   report.append(dict(frame=n,tag=row['tag'],lines=T[n][0],outside=outside,overlap=overlap,fresh=fresh,sticky=sticky))
 result={'counts':dict(count),'all_non262':[(n,sc) for n,(sc,b) in T.items() if sc!=262],'frames':report}
 (D/'health-fixtures.json').write_text(json.dumps(result,indent=2))
 print(json.dumps({'counts':result['counts'],'all_non262':result['all_non262'],'outside':[x for x in report if x['outside']]},indent=2))
 assert count['positive']>0 and count['negative']>0 and count['mismatch']==0 and count['non262']==0
