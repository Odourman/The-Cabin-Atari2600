"""Bounded real Stella input-only natural search. No fixture, save-state, ROM mutation, RNG RAM override.
Host seed controls emulator startup only. Actual H5 joystick pairs supplied using FIFO."""
import os,sys,pathlib,subprocess,gzip,json,signal,hashlib,time,random,collections,concurrent.futures,math,struct
D=pathlib.Path(__file__).resolve().parent; V=D.parent/'ver'; K=D.parent/'kit/kit'; ROM=V/'src/mask/build/TheCabin_NTSC_F6.bin'; OUT=D/'natural';OUT.mkdir(exist_ok=True)
SHA='d9e319a658443ad9b4e2cda86fb0582dd7913fc228611e0c884bc1b987ada9a1';assert hashlib.sha256(ROM.read_bytes()).hexdigest()==SHA
PATHS=json.loads((D.parent/'dev/src/mask/catalog.json').read_text())['paths']; HOST=D/'lean';HOST.mkdir(exist_ok=True)
for mode,expected in [('normal','a33711f7e9116bb7a59b7fb84c721c2a62d43b2d0e48b7ffb74dfebfce8feb85'),('expert','1fae6d0eccf736303a9bc8a4b4f762bba385a003fe91aee36358933d82973b3c')]:
 n='stella-expert-observer' if mode=='expert' else 'stella-observer'; b=bytearray((V/'observer'/'stella-observer').read_bytes());off=0x6bef68;end=0x6bef9b;assert b[off:off+7].hex()=='488d3dd6f90200';base=63 if mode=='normal' else 127;code=b'\x8b\x05'+struct.pack('<i',0x9210ac-(off+6))+b'\xc1\xe8\x08\x83\xe0\x01\x01\xc0\xbb'+struct.pack('<I',base)+b'\x29\xc3';code+=b'\xe9'+struct.pack('<i',0x6bed7f-(off+len(code)+5));b[off:end]=code+b'\x90'*(end-off-len(code));off=0x6c0577;assert b[off:off+7].hex()=='c6054f402c0000';b[off:off+7]=b'\x83\x25'+struct.pack('<i',0x9845cc-(off+7))+b'\0';p=HOST/n;p.write_bytes(b);p.chmod(0o755);assert hashlib.sha256(b).hexdigest()==expected
MOV=[(7,1,0),(11,-1,0),(13,0,1),(14,0,-1),(5,1,1),(6,1,-1),(9,-1,1),(10,-1,-1),(15,0,0)]
DX=[8,-8,0,0,6,6,-6,-6];DY=[2,2,12,-8,10,-6,10,-6]
class Policy:
 def __init__(self,seed,style):self.rng=random.Random(seed);self.style=style;self.last=15;self.goal=0;self.episodes=0
 def pick(self,a,f):
  if not a or not a[64]:return 15,0
  if a[65]:return (31,0) if a[65]>=78 and f%24 in (6,7) else (15,0)
  x,y=a[12:14]; mons=[(a[71+i]+5,a[73+i]+7,a[85+i],a[79+i]) for i in range(2) if a[69+i]];vines=[(cx*4,cy*8) for i in range(2) for cx,cy in PATHS[a[i]//16][:a[2+i]]]
  # Prefer mature ranks and two living enemies. Never attack monsters on purpose.
  # Evaluate candidate movements by projected minimum distance to predicted chasers, wall clearance, and rank slowdown.
  def evaluate(j,dx,dy):
   t=12 if self.style==0 else 20; nx=max(0,min(96,x+dx*t*(.85 if dx and dy else 1.25)));ny=max(0,min(88,y+dy*t*(.85 if dx and dy else 1.25)))
   collision=any(nx<vx+4 and nx+8>vx and ny<vy+8 and ny+12>vy for vx,vy in vines)
   if collision:nx=(nx+x)/2;ny=(ny+y)/2
   ds=[]
   for mx,my,d,s in mons:
    dd=[(1,0),(-1,0),(0,1),(0,-1)][d&3];px=mx+dd[0]*t*s/256;py=my+dd[1]*t*s/256
    ds.append(min(math.hypot((nx+3)-px,(ny+5)-py),math.hypot((nx+3)-mx,(ny+5)-my)+5))
   dist=min(ds,default=75);edge=min(nx,96-nx,ny,88-ny);center=math.hypot(nx-48,ny-44)
   score=dist+min(edge,16)*(.5 if self.style==0 else .9)-.035*center-6*collision+.5*(j==self.last)
   if not mons:score= -center+min(edge,20)*.4-8*collision+(.2 if j==self.last else 0)
   return score
  j,dx,dy=max(MOV,key=lambda z:evaluate(*z)); self.last=j
  # Deliberately test manual cuts when both live, ranks long, and no imminent body danger. Do not cut continually.
  if len(mons)==2 and a[2]+a[3]>=36 and not a[19] and not a[93] and f% (7 if self.style==0 else 11)==0:
   for k,(joy,*_) in enumerate(MOV[:8]):
    ax=x+DX[k];ay=y+DY[k]
    if any(ax<vx+4 and ax+8>vx and ay<vy+8 and ay+8>vy for vx,vy in vines) and all(not(ax<mx+7 and ax+8>mx and ay<my+9 and ay+8>my-7) for mx,my,*_ in mons):return joy,1
  return j,0

def run(mode,seed,style,n=7000):
 name=f'{mode}_{seed}_{style}';out=OUT/name;out.mkdir(exist_ok=False);home=out/'home';home.mkdir();fifo=out/'control.fifo';os.mkfifo(fifo);fd=os.open(fifo,os.O_RDWR);obs=HOST/('stella-expert-observer' if mode=='expert' else 'stella-observer');env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),LD_LIBRARY_PATH=str(K/'lib'),SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='dummy',RR_START_DIR=str(out),RR_SEED=str(seed),QUAL_H5='1',H5_RECORD_GUARD_FAILURE='1',CABIN_TIMER_FIRST_ONLY='1',THECABIN_TIA_TRACE='1',RR_LOADED_ROM=str(out/'loaded.bin'),CABIN_INPUT_RECORD=str(out/'input.bin'),QUAL_MODE='normal',H5_TAPE=str(fifo));args=[str(obs),'-fullscreen','0','-vsync','0','-speed','8','-turbo','1','-video','software','-autopause','0','-plr.stats','0','-bs','F6','-ld','A' if mode=='expert' else 'B','-format','NTSC','-audio.enabled','1',str(ROM)]
 ctrl=Policy(seed,style);a=None;start=None;f=0;prev=None;poll=[];cnt=collections.Counter();maxvb=0;maxrank=0;maxclock=0;maxdualrank=0;witness=[];errors=[];t0=time.monotonic();done=False;proc=None
 try:
  with (out/'stdout.log').open('wb') as stdout,gzip.open(out/'tia.log.gz','wb',compresslevel=1) as gz,(out/'commands.bin').open('wb') as tape:
   proc=subprocess.Popen(args,env=env,stdout=stdout,stderr=subprocess.PIPE,start_new_session=True)
   def send():
    cmd=bytes(ctrl.pick(a,f));os.write(fd,cmd);tape.write(cmd)
   for line in proc.stderr:
    gz.write(line)
    if line.startswith(b'HEALTH_TIMINT,'):poll.append(tuple(map(int,line.split(b',')[1:5])))
    elif line.startswith(b'H5_FIXTURE_READBACK,'):raise AssertionError('unexpected fixture')
    elif line.startswith(b'H5_TAPE_START,'):start=int(line.split(b',')[1]);send()
    elif line.startswith(b'CABIN_FRAME,'):
     _,i,lines,h=line.strip().split(b',');f=int(i);a=bytes.fromhex(h.decode());b=prev;prev=a
     if f>=4:
      assert len(poll)==2,(name,f,poll)
      vb,oscy=poll[0][1],poll[1][1];cnt['mature']+=1;maxvb=max(maxvb,vb)
      if vb>2600 or oscy>2150 or int(lines)!=262 or any(p[3]&128 for p in poll):witness.append(dict(frame=f,vb=vb,os=oscy,poll=poll,pre=b.hex(),post=a.hex(),lines=int(lines)))
      if a[64] and not a[65] and not b[65]:
       cnt['live']+=1;dual=bool(b[69] and b[70]);cnt['dual']+=dual;maxrank=max(maxrank,a[2]+a[3]);maxclock=max(maxclock,a[66]*3600+a[67]*60+a[68]);fresh=bool(a[93]==5 and not b[19] and not b[110]&128);cut=(a[24]-b[24])%256==1;cnt['fresh']+=fresh;cnt['dual_fresh']+=dual and fresh;cnt['dual_cut']+=dual and cut;cnt['dual_fresh_cut']+=dual and fresh and cut;cnt['dual_fresh_cut_alt']+=dual and fresh and cut and a[:2]!=b[:2];cnt['minute']+=a[66]!=b[66]
       if dual:maxdualrank=max(maxdualrank,b[2]+b[3])
       if bool(a[116]&64)!=(mode=='expert'):errors.append(['mode',f])
      cnt['death']+=bool(a[65] and not b[65]);cnt['restart']+=bool(not a[65] and b[65])
     poll=[]
     if f>=n:done=True;break
     if start is not None:send()
  assert done and (out/'loaded.bin').read_bytes()==ROM.read_bytes()
  ts=(out/'commands.bin').read_bytes();checked=0
  for l in gzip.open(out/'tia.log.gz','rb'):
   if l.startswith(b'CABIN_FRAME,'):
    _,i,_,h=l.strip().split(b',');i=int(i);a=bytes.fromhex(h.decode());j=i-start-1
    if i>=4 and a[64] and not a[65] and 0<=2*j+1<len(ts):
     checked+=1
     if (a[29],int(not a[110]&128))!=(ts[2*j]&15,ts[2*j+1]):errors.append(['input',i])
  cnt['input_checked']=checked
 finally:
  if proc:
   try:os.killpg(proc.pid,signal.SIGKILL);proc.wait(timeout=5)
   except ProcessLookupError:pass
  os.close(fd);fifo.unlink(missing_ok=True)
 result=dict(name=name,mode=mode,seed=seed,style=style,complete=done,frame=f,tape_start=start,counts=dict(cnt),maxvb=maxvb,maxrank=maxrank,maxclock=maxclock,maxdualrank=maxdualrank,witness=witness,errors=errors,rom_sha=SHA,observer_sha=hashlib.sha256(obs.read_bytes()).hexdigest(),elapsed=time.monotonic()-t0,fixture=None)
 (out/'run.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True);return result
if __name__=='__main__':
 jobs=[('normal',987654321,0,7000),('expert',987654321,0,7000),('normal',987654322,1,7000),('expert',987654322,1,7000)]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
  for x in e.map(lambda z:run(*z),jobs):pass
