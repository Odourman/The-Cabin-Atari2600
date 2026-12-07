from pathlib import Path
import shutil,subprocess,re,json,hashlib,gzip,collections,itertools,struct,difflib
import model as m
import numpy as np
D=Path(__file__).parent; F=D/'gfx/source/fullgame'; O=D/'results'; R=m.ROM; S=m.S
DASM=str(D/'kit/kit/bin/dasm')
def sha(x):return hashlib.sha256(x).hexdigest()
def bank_patch(name,bank,file,old,new,allowed):
 p=D/'experiments'/name;p.mkdir(parents=True,exist_ok=True)
 for f in F.iterdir():
  if f.is_file():shutil.copy2(f,p/f.name)
 s=(p/file).read_text();assert s.count(old)==1;(p/file).write_text(s.replace(old,new,1))
 with (p/'build.log').open('w') as log:subprocess.run([DASM,'prototype.asm',f'-DBANK={bank}','-f3','-obank.bin','-lbank.lst','-sbank.sym'],cwd=p,stdout=log,stderr=subprocess.STDOUT,check=True)
 b=(p/'bank.bin').read_bytes();assert len(b)==4096
 dif=[i+0xf000 for i,(a,c) in enumerate(zip(R[4096*bank:4096*(bank+1)],b)) if a!=c];assert all(allowed[0]<=a<allowed[1] for a in dif),(name,dif)
 (p/'change.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),(p/file).read_text().splitlines(True),fromfile='a/fullgame/'+file,tofile='b/fullgame/'+file)))
 return {(bank,a):b[a-0xf000] for a in dif},dict(name=name,bank=bank,changed=len(dif),range=[hex(x) for x in allowed],bank_sha=sha(b))
cool,ci=bank_patch('cool',3,'game.inc','        lda Cool\n        beq Attack\n        lda Cool\n        beq Long428\n        jmp FireDone\nLong428\nAttack','        lda Cool\n        beq Attack\n        jmp FireDone\nCoolRecovered\n        ds 4,$EA\nLong428\nAttack',(0xf3f5,0xf3fc))
s=(F/'h5_dual.inc').read_text();a=s.index('H5BoundLo\n');b=s.index('        align 256\nH5SpanLo',a)
bound,bi=bank_patch('bound',2,'h5_dual.inc',s[a:b],'H5BoundLo\n        ds 256,$A5\nH5BoundHi\n        ds 256,$5A\n',(0xf600,0xf800))
s=(F/'logic.inc').read_text();a=s.index('\nGetRow\n')+1;b=s.index('\nCut\n',a)
getrow,gi=bank_patch('getrow',1,'logic.inc',s[a:b],'GetRow\n        ds $F109-*,$A5\n',(0xf0e2,0xf109))
print('built',ci,bi,gi,flush=True)
class Probe(m.CPU):
 def __init__(self,overlay=None,guard=None):super().__init__(overlay);self.guard=guard or [];self.romreads=collections.Counter();self.access=[];self.track=False
 def read(self,a):
  if a>=0xf000:
   bank=(a-0xfff6) if 0xfff6<=a<=0xfff9 else self.bank
   if any(bank==b and lo<=a<hi for b,lo,hi in self.guard):raise AssertionError(('forbidden functional read',bank,hex(a),hex(self.pc)))
   if self.track:self.romreads[(bank,a)]+=1
  if self.track and 0x80<=a<0xf5:self.access.append((self.cy,self.bank,self.pc,'R',a))
  return super().read(a)
 def write(self,a,v):
  if self.track and 0x80<=a<0xf5:self.access.append((self.cy,self.bank,self.pc,'W',a))
  return super().write(a,v)
 def fireprefix(self,inp,cool,p):
  self.reset();self.bank=3;self.pc=S[3]['FireSampled'];self.mem[0xEE]=inp;self.mem[0x94]=cool;self.mem[0x93]=77;self.a=17;self.x=83;self.y=122;self.c=p&1;self.z=(p>>1)&1;self.n=(p>>2)&1;self.v=(p>>3)&1;self.push(1);self.push(255)
  while self.pc not in (0x200,S[3]['Attack']):self.step();assert self.cy<100
  return (self.pc,self.a,self.x,self.y,self.c,self.z,self.n,self.v,self.sp,bytes(self.mem[128:]),self.cy)
a=Probe();b=Probe(cool);hist=collections.Counter();n=0
for inp,cd,p in itertools.chain(itertools.product(range(256),range(256),[0]),itertools.product([0,127,128,255],[0,1,255],range(16))):
 x=a.fireprefix(inp,cd,p);y=b.fireprefix(inp,cd,p);assert x[:-1]==y[:-1];hist[x[-1]-y[-1]]+=1;n+=1
print('cool prefix',n,hist,flush=True)
(O/'cool.json').write_text(json.dumps(dict(**ci,cases=n,savings=dict(hist),attack_entry_flags_exact=True),indent=2))
p= D/'cp2/delivery/native/cp2-phase';assert sha((p/'loaded.bin').read_bytes())==sha(R)
rows={};fi={};poll=[]
for l in gzip.open(p/'tia.log.gz','rt'):
 if l.startswith('H5_FIXTURE_READBACK,'):
  _,n,a=l.strip().split(',');fi[int(n)]=bytes.fromhex(a)
 if l.startswith('HEALTH_TIMINT,'):poll.append(int(l.split(',')[2]))
 if l.startswith('CABIN_FRAME,'):
  _,n,sc,raw=l.strip().split(',');rows[int(n)]=(bytes.fromhex(raw),poll,int(sc));poll=[]
assert len(fi)==432
fixtures=json.loads((D/'cp2/cp2/phase.json').read_text());assert len(fixtures)==432
rawframes={};rawmasks={}
with gzip.open(p/'native-frames.gz','rb') as f,gzip.open(p/'p1-mask.gz','rb') as g:
 assert struct.unpack('<I',f.read(4))[0]==51200
 for j in range(len(rows)):
  n,cy,sm=struct.unpack('<QQQ',f.read(24));r=f.read(51200);assert struct.unpack('<Q',g.read(8))[0]==n;k=g.read(51200);rawframes[n]=np.frombuffer(r,dtype='u1').reshape(320,160);rawmasks[n]=np.frombuffer(k,dtype='u1').reshape(320,160)
 assert not f.read(1) and not g.read(1)
results=[];access=collections.defaultdict(collections.Counter);readaddrs=set();guard=[(2,0xf600,0xf800),(1,0xf0e2,0xf109)]
for i,(n,raw) in enumerate(sorted(fi.items())):
 raw=raw+rows[n-1][0][117:];a=Probe(guard=guard);a.track=True;x=a.full(raw,255,63,140);assert x[:2]==tuple(rows[n][1]) and bytes(a.mem[128:256])==rows[n][0],(n,x,rows[n][1]);assert x[2:4]==(76,192)
 readaddrs.update(a.romreads)
 for cy,bank,pc,kind,addr in a.access:
  stage=('OS' if cy>15000 else 'visible' if cy>3000 else 'VB')
  access[addr][(stage,kind)]+=1
 for over in (bound,getrow,cool):
  b=Probe(over,guard);y=b.full(raw,255,63,140);assert bytes(a.mem[128:245])==bytes(b.mem[128:245]),n
  assert a.writes==b.writes or over is cool,n
  assert y[1:]==x[1:],(n,x,y)
  if over is not cool:assert x==y and bytes(a.mem[128:256])==bytes(b.mem[128:256])
 q=fixtures[i];pix=(rawframes[n]==12)&(rawmasks[n]!=0);white=int(pix.sum());results.append(dict(frame=n,fixture=q,vb=x[0],os=x[1],stack=x[4],white=white))
 if i%100==0:print('replay',i,n,x,flush=True)
(O/'phase_replay.json').write_text(json.dumps(dict(frames=results,count=len(results),max_vb=max(q['vb'] for q in results),max_os=max(q['os'] for q in results),white_zero=sum(q['white']==0 for q in results),functional_reads=len(readaddrs),overlays=[bi,gi,ci]),indent=2))
(O/'ram_access_observed.json').write_text(json.dumps({f'{a:02X}':{f'{k[0]}_{k[1]}':v for k,v in c.items()} for a,c in access.items()},indent=2))
print('done phase',len(results),flush=True)
