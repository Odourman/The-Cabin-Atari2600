import model as m, json, re, shutil, subprocess, hashlib,difflib, gzip,collections,itertools
from pathlib import Path
D=Path(__file__).parent; F=D/'gfx/source/fullgame'; O=D/'results'; R=m.ROM; S=m.S
p=D/'experiments/maskpad';p.mkdir(exist_ok=True)
for f in F.iterdir():
 if f.is_file():shutil.copy2(f,p/f.name)
f=p/'render_data.inc';s=f.read_text();t=s.replace('        align 256\nMask1','        ds $FC00-*,$A5\nMask1').replace('        align 256\nMask2','        ds $FD00-*,$5A\nMask2');assert t!=s;f.write_text(t)
(p/'change.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),t.splitlines(True),fromfile='a/fullgame/render_data.inc',tofile='b/fullgame/render_data.inc')))
with (p/'build.log').open('w') as log:subprocess.run([str(D/'kit/kit/bin/dasm'),'prototype.asm','-DBANK=0','-f3','-obank.bin','-lbank.lst','-sbank.sym'],cwd=p,stdout=log,stderr=subprocess.STDOUT,check=True)
b=(p/'bank.bin').read_bytes();holes=set(range(0xfb96,0xfc00))|set(range(0xfc96,0xfd00));ov={(0,i+0xf000):c for i,(a,c) in enumerate(zip(R[:4096],b)) if a!=c};assert {a for _,a in ov}==holes
# Proof over all 688 prefix states and all 13 rows, comparing catalogue geometry and exact full/span lookup.
cat=json.load(open(F/'catalog.json'));spans=cat['spans'];paths=cat['paths'];codes={tuple(v):i for i,v in enumerate(spans)};prefixes=[[],[]];reads=0
for k,path in enumerate(paths):
 for length in range(len(path)+1):
  row=[]
  for y in range(13):
   xs=[x for x,q in path[:length] if q==y];code=codes[min(xs),max(xs)] if xs else 0;assert 0<=code<150;row.append(code);reads+=1
  prefixes[k//8].append(row)
# Actual masks match independent PF geometry mapping; support per row for all pairings and doors.
import numpy as np
masks=np.array([[R[S[0][f'Mask{i}']-0xf000+j] for i in range(4)] for j in range(150)],dtype='u1')
for j,(lo,hi) in enumerate(spans):
 c=[int(lo<=x-7<=hi and lo>=0) for x in range(40)];v=[]
 for off in (0,20):
  d=c[off:off+20];v += [sum(d[i]<<(i+4) for i in range(4)),sum(d[i+4]<<(7-i) for i in range(8)),sum(d[i+12]<<i for i in range(8))]
 assert list(masks[j])==v[1:5],(j,v,masks[j])
# Actual sprite pointer domain includes arbitrary legal clipping coordinates and all source y reads, even unused rows.
ptrcount=0;dummy=0
for pose in range(13):
 for origin in range(-8,100):
  p0=S[0][f'Sprite{pose}']-origin
  for y in range(100):
   a=p0+y;assert a not in holes,(pose,origin,y,hex(a));ptrcount+=1
   if a>>8!=p0>>8:
    d=(p0&0xff00)|(a&255);assert d not in holes,(pose,origin,y,hex(d));dummy+=1
# Every arbitrary direct absolute operand and branch candidate hitting holes must be the two masks.
static=[]
for l in (F/'build/bank0.lst').read_text().splitlines():
 q=re.match(r'^\s*\d+\s+(f[0-9a-f]{3})\s+((?:[0-9a-f]{2}\s+){1,3})([a-z]{3})\s*(.*?)\s*$',l)
 if not q:continue
 bb=bytes.fromhex(q[2]);op=q[3];arg=q[4].split(';')[0].strip();a=int(q[1],16)
 if op in ('lda','sta','ldx','ldy','stx','sty','adc','sbc','and','ora','eor','cmp','cpx','cpy','inc','dec','bit','asl','lsr','rol','ror','jsr','jmp') and len(bb)==3:
  base=bb[1]+256*bb[2];ind=arg.endswith((',x',',y'));eff=set(range(base,base+(256 if ind else 1)));du={(base&0xff00)|((base+i)&255) for i in range(256) if base%256+i>=256} if ind else set()
  if (eff|du)&holes:
   assert arg in ('Mask0,x','Mask0,y','Mask1,x','Mask1,y') and base%256==0,(a,arg,op);static.append([hex(a),op,arg])
 if op in ('bcc','bcs','beq','bne','bmi','bpl','bvs','bvc') and len(bb)==2:assert a+2+int.from_bytes(bb[1:],'little',signed=True) not in holes
class C(m.CPU):
 def read(self,a):
  assert not(self.bank==0 and a in holes),('mask pad read',hex(a),hex(self.pc));return super().read(a)
# All 432 exact archived fixtures. Same baseline/native state and timer; overlay exact all RAM and model TIA.
rows={};fi={};poll=[]
for l in gzip.open(D/'cp2/delivery/native/cp2-phase/tia.log.gz','rt'):
 if l.startswith('H5_FIXTURE_READBACK,'):
  _,n,a=l.strip().split(',');fi[int(n)]=bytes.fromhex(a)
 if l.startswith('HEALTH_TIMINT,'):poll.append(int(l.split(',')[2]))
 if l.startswith('CABIN_FRAME,'):
  _,n,sc,raw=l.strip().split(',');rows[int(n)]=(bytes.fromhex(raw),poll);poll=[]
for n,raw in fi.items():
 a=C();c=C(ov);s=raw+rows[n-1][0][117:];x=a.full(s,255,63,140);y=c.full(s,255,63,140);assert x==y and x[:2]==tuple(rows[n][1]) and bytes(a.mem[128:256])==bytes(c.mem[128:256])==rows[n][0] and a.writes==c.writes
# Data cost alternatives: dictionary per row versus raw 36-byte Mix. All prefix pairs incl all door combinations. No reachable claim.
P,Q=map(np.array,prefixes);classes=[];global_classes=set();total=0;change_stats=collections.Counter();prev=None;streams=[]
for row in range(2,11):
 u=np.unique(P[:,row]);v=np.unique(Q[:,row]);data=masks[u[:,None]]|masks[v[None,:]];flat=data.reshape(-1,4);f=set(map(tuple,flat.tolist()));global_classes.update(f)
 classes.append(dict(row=row,upper_codes=len(u),lower_codes=len(v),pairs=len(u)*len(v),unique_mask_tuples=len(f),dict_bytes=4*len(f),index_bytes=len(u)*len(v),total=len(u)*len(v)+4*len(f)))
# Each pair of prefixes, 9 exact rows before wall overlay. Count run-length for equal adjacent tuples.
stack=np.stack([masks[P[:,r,None]]|masks[Q[None,:,r]] for r in range(2,11)],axis=2);assert stack.shape==(len(P),len(Q),9,4)
changes=np.any(stack[:,:,1:]!=stack[:,:,:-1],axis=3).sum(axis=2)+1
for n in range(1,10):change_stats[n]=int((changes==n).sum())
# A one-byte run count + four mask bytes, 5 bytes per run; current 36 raw. This does not include doors; door wall changes may add runs.
# Dynamic decode costs must fit actual visible deadlines, no RAM savings approved.
res=dict(bank_sha=hashlib.sha256(b).hexdigest(),changed_bytes=len(ov),ranges=['FB96..FBFF','FC96..FCFF'],prefix_states=len(P)+len(Q),prefix_row_checks=reads,sprite_address_checks=ptrcount,sprite_dummy_checks=dummy,static_possible_accesses=static,qualified_model_fixtures=len(fi),rank_data={'per_register_unique_values':[len(set(masks[:,i])) for i in range(4)],'global_merged_tuples':len(global_classes),'classes_by_row':classes,'rank_prefix_pairs':len(P)*len(Q),'run_histogram_without_walls':dict(change_stats),'rle_min_bytes':5*int(changes.min()),'rle_max_bytes':5*int(changes.max()),'rle_mean_bytes':float(5*changes.mean()),'raw_bytes':36,'limitations':'No wall timing or decoder implemented; RLE worst case can exceed raw. Use raw fixed arrays as default.'})
(O/'mask_holes.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
