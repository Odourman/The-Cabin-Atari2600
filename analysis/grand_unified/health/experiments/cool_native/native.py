import os,subprocess,time,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent; kit=D.parent.parent/'kit/kit';home=D/'home';home.mkdir(exist_ok=True)
env=dict(os.environ,PATH=str(kit/'bin')+':'+os.environ['PATH'],LD_LIBRARY_PATH=str(kit/'lib'),HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='x11')
def xdo(*args):return subprocess.check_output(['xdotool',*args],env=env,text=True,stderr=subprocess.STDOUT).strip()
with (D/'emu.log').open('w') as log:
 p=subprocess.Popen(['stella','-debug','-fullscreen','0','-vsync','0','-video','software','-autopause','0','-bs','4K','-format','NTSC','-audio.enabled','0','-dev.settings','1','-dev.ramrandom','0','-dev.cpurandom','0',str(D/'probe.bin')],env=env,stdout=log,stderr=subprocess.STDOUT)
 try:
  for i in range(60):
   try:w=xdo('search','--onlyvisible','--pid',str(p.pid)).splitlines()[-1];xdo('windowfocus',w);break
   except Exception:time.sleep(.1)
  else:raise RuntimeError('No Stella window')
  time.sleep(.5);s=D/'check.script';s.write_text('dump $80 $ff 7\n');xdo('type','break $f09c');xdo('key','Return');time.sleep(.15);xdo('type','run');xdo('key','Return');time.sleep(2);xdo('type',f'exec {s} check');xdo('key','Return');q=home/'probe_dbg_check.dump'
  for i in range(100):
   if q.exists() and q.stat().st_size>500:break
   time.sleep(.1)
  else:raise TimeoutError('no debugger dump')
  ls=q.read_text().splitlines();a=bytes(int(t,16) for l in ls[:8] for t in l.split(':')[1].replace('-','').split());xc=bytes(int(t,16) for t in next(l for l in ls if l.startswith('XC:')).split(':')[1].replace('-','').split());pc=xc[0]+xc[1]*256
  print(pc,a.hex(),flush=True);assert pc==0xf09c and a[:4]==bytes([0,4,0,0xa5]),(pc,a[:4]);res=dict(status='PASS',cases=1024,ram=a.hex(),pc=hex(pc),rom_sha=hashlib.sha256((D/'probe.bin').read_bytes()).hexdigest(),timer='RIOT TIM1T; compared return A, P, PrevFire and exact 0/5 cycle delta; attack stub only',scope='isolated 4K CPU microprobe, not gameplay or video equivalence');(D/'native-result.json').write_text(json.dumps(res,indent=2));print(res)
 finally:p.terminate();p.wait(timeout=5)
