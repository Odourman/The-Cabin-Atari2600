import os,subprocess,time,signal,sys,json,pathlib,gzip,hashlib,shutil
D=pathlib.Path('.').resolve(); out=D/'runs'/'REBAL_ui_X11';out.mkdir();home=out/'home';home.mkdir()
kit=D/'kit/kit';rom=D/'../runs/rebalance/build/TheCabin_NTSC_F6.bin';obs=D/'observer'; n=2200
env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),LD_LIBRARY_PATH=str(kit/'lib'),SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='x11',RR_START_DIR=str(out),RR_SEED='987654321',QUAL_H5='1',H5_RECORD_GUARD_FAILURE='1',CABIN_RECORD_LIMIT=str(n),CABIN_TIMER_FIRST_ONLY='1',THECABIN_TIA_TRACE='1',THECABIN_REALTIME='1',H5_DONE=str(out/'complete.marker'),CABIN_NATIVE_FRAMES=str(out/'native-frames.gz'),CABIN_NATIVE_AUDIO=str(out/'native-audio.s16'),CABIN_P1_MASK=str(out/'p1-mask.gz'),RR_LOADED_ROM=str(out/'loaded.bin'),CABIN_INPUT_RECORD=str(out/'input.bin'))
cmd=[str(obs),'-fullscreen','0','-vsync','0','-speed','1','-turbo','0','-video','software','-autopause','0','-plr.stats','0','-bs','F6','-ld','A','-format','NTSC','-audio.enabled','1',str(rom)]
commands=[];checks=[];rows=[];last=[0,b''];buf=b''
with (out/'stdout.log').open('wb') as stdout,(out/'trace.log').open('wb') as stderr:
 proc=subprocess.Popen(cmd,env=env,stdout=stdout,stderr=stderr);f=(out/'trace.log').open('rb')
 def sample():
  global buf
  buf+=f.read()
  lines=buf.split(b'\n');buf=lines.pop()
  for l in lines:
   if l.startswith(b'CABIN_FRAME,'):
    a=l.split(b',');last[:]=[int(a[1]),bytes.fromhex(a[3].decode())]; rows.append((last[0],int(a[2]),last[1]))
 def until(pred,timeout=12):
  t=time.monotonic()+timeout
  while time.monotonic()<t:
   sample()
   if pred():return
   if proc.poll() is not None:break
   time.sleep(.01)
  raise RuntimeError(('wait failed',last[0],proc.poll()))
 def frame(k):until(lambda:last[0]>=k)
 def key(c,k):
  sample();subprocess.run([str(kit/'bin/xdotool'),c,k],env=env,check=True);commands.append([last[0],c,k])
 def state(label,*pred):
  sample(); b=last[1];m=dict(frame=last[0],mode=b[0x74],init=b[0x40],dead=b[0x41],fire=b[0x13],swing=b[0x14],sec=b[0x43],tick=b[0x16],best=list(b[0x70:0x74]),timer=list(b[0x4b:0x4d]));checks.append([label,m,all(p(m) for p in pred)])
 try:
  for i in range(160):
   z=subprocess.run([str(kit/'bin/xdotool'),'search','--onlyvisible','--pid',str(proc.pid)],env=env,capture_output=True,text=True)
   if z.returncode==0 and z.stdout.strip():break
   time.sleep(.025)
  subprocess.run([str(kit/'bin/xdotool'),'windowfocus',z.stdout.splitlines()[0]],env=env,check=True)
  def advance(n):frame(last[0]+n)
  def many(*keys):
   sample();subprocess.run([str(kit/'bin/xdotool'),'keydown','--delay','0',*keys],env=env,check=True);commands.append([last[0],'keydown-multiple',list(keys)])
  def at(mem):return last[1][mem-0x80]
  def live():return at(0xC0)==1 and at(0xC1)==0
  def title():return at(0xC0)==128 and at(0xC1)==255
  frame(125);state('cold title idle 120+ frames: no gameplay tick, elapsed seconds or spawn timer',lambda m:m['mode']==0 and m['init']==128 and m['dead']==255 and m['tick']==255 and m['sec']==0 and m['timer']==[0,0])
  key('keydown','space');advance(13);state('Classic starts; carries no swing',lambda m:m['mode']==0 and m['init']==1 and m['dead']==0 and m['swing']==0);key('keyup','space')
  advance(7);press=last[0];key('keydown','space');advance(12);state('fresh FIRE after release swings',lambda m:any(i>press and b[0x5D] for i,h,b in rows));key('keyup','space')
  # F5/F6 are the legacy emulator's player-0 difficulty shortcuts; read stream
  # must independently prove that DIP actually changed or no gate is credited.
  key('key','F5');advance(12);key('key','F6');advance(12);state('selected Classic remains during attempted DIP flip',lambda m:m['mode']==0 and m['init']==1)
  until(lambda:at(0xC1)>=72 and at(0xC0)==1,timeout=27);cr=list(last[1][112:116]);state('Classic natural death updates only Classic record',lambda m:m['best'][:2]!=[0,0] and m['best'][2:]==[0,0])
  key('keydown','F1');advance(14);state('SELECT on results sends player to Expert title',lambda m:m['mode']==64 and m['init']==128 and m['best']==cr);key('keyup','F1')
  advance(8);many('F1','space');advance(12);state('simultaneous SELECT + clean FIRE toggles to Classic before start',lambda m:m['mode']==0 and m['init']==1 and m['swing']==0);key('keyup','F1');key('keyup','space')
  advance(6);many('F2','F1','space');advance(12);state('RESET overrides SELECT and FIRE while live',lambda m:m['mode']==0 and m['init']==1 and m['swing']==0 and m['sec']==0 and m['best']==cr);key('keyup','F2');key('keyup','F1');key('keyup','space')
  until(lambda:at(0xC1)>=72 and at(0xC0)==1,timeout=27)
  key('keydown','F1');advance(14);key('keyup','F1');advance(5)
  state('Expert title after second result',lambda m:m['mode']==64 and m['init']==128 and m['best'][2:]==[0,0])
  key('keydown','space');advance(10);key('keyup','space')
  until(lambda:at(0xC1)>=72 and at(0xC0)==1,timeout=27);er=list(last[1][112:116]);state('Expert natural death updates only its own record',lambda m:m['mode']==64 and m['best'][:2]!=[0,0] and m['best'][2:]!=[0,0])
  advance(8);key('keydown','space');advance(10);state('FIRE on result restarts Expert and preserves both records',lambda m:m['mode']==64 and m['init']==1 and m['dead']==0 and m['best']==er and m['swing']==0);key('keyup','space')
  until(lambda:(out/'complete.marker').exists(),timeout=42)

 finally:
  proc.terminate();proc.wait(timeout=5);f.close()
(out/'commands.json').write_text(json.dumps(commands));(out/'checks.json').write_text(json.dumps(checks,indent=2))
assert (out/'complete.marker').exists() and (out/'loaded.bin').read_bytes()==rom.read_bytes()
with (out/'trace.log').open('rb') as f,gzip.open(out/'tia.log.gz','wb',compresslevel=1) as g: shutil.copyfileobj(f,g)
(out/'trace.log').unlink()
(out/'rows.json').write_text(json.dumps([[i,h,b.hex()] for i,h,b in rows]))
sw_frames=[]; fi=0
with gzip.open(out/'tia.log.gz','rt') as f:
 for l in f:
  if l.startswith('CABIN_FRAME,'):fi=int(l.split(',')[1])
  elif l.startswith('H5_RIOT_INPUT,'):
   _,_,addr,value=l.strip().split(',')
   if addr=='642':sw_frames.append((fi,int(value)))
dip=[x[0] for x in checks if x[0].startswith('selected Classic')][0]
fr=next(m['frame'] for label,m,ok in checks if label==dip)
assert {v&64 for i,v in sw_frames if fr-38<=i<=fr}=={0,64},[x for x in sw_frames if fr-38<=x[0]<=fr]
assert all(h==262 for i,h,b in rows if i>1)
print(json.dumps(checks,indent=2))
assert all(x[2] for x in checks),checks

