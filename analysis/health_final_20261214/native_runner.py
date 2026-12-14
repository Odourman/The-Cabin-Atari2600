"""Run exact archived observer (or extended observer), one sealed case, no production changes."""
from pathlib import Path
import subprocess,os,sys,time,gzip,hashlib,shutil,json
D=Path(__file__).resolve().parent; kit=D/'kit/kit';rom=Path(sys.argv[1]).resolve();out=D/'runs'/sys.argv[2];n=int(sys.argv[3]); mode=sys.argv[4]; tape=sys.argv[5];fixture=sys.argv[6] if len(sys.argv)>6 else '-';out.mkdir(parents=True,exist_ok=False);home=out/'home';(home/'.config/stella').mkdir(parents=True);env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),LD_LIBRARY_PATH=str(kit/'lib'),SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='x11',RR_START_DIR=str(out),RR_SEED=os.getenv('NEW_SEED','987654321'),QUAL_H5='1',H5_RECORD_GUARD_FAILURE='1',CABIN_RECORD_LIMIT=str(n),CABIN_TIMER_FIRST_ONLY='1',RC1_REGISTERS='1',THECABIN_TIA_TRACE='1',H5_DONE=str(out/'complete.marker'),CABIN_NATIVE_FRAMES=str(out/'native-frames.gz'),CABIN_NATIVE_AUDIO=str(out/'native-audio.s16'),CABIN_P1_MASK=str(out/'p1-mask.gz'),RR_LOADED_ROM=str(out/'loaded.bin'))
if tape!='-':env.update(CABIN_INPUT_REPLAY=str(Path(tape).resolve()),RR_INPUT_RECEIPT=str(out/'receipt.bin'))
else:env.update(CABIN_INPUT_RECORD=str(out/'input.bin'),QUAL_MODE=os.getenv('POLICY',mode))
if fixture!='-':env['CABIN_FIXTURE_FILE']=str(Path(fixture).resolve())
if mode=='camper' or os.getenv('NEW_CAMPER'):env['H5_CAMPER']='1'
if os.getenv('P2_LIGHT'):env.pop('RC1_REGISTERS',None)
if os.getenv('P2_NO_AUDIO'):env.pop('CABIN_NATIVE_AUDIO',None)
if os.getenv('P2_BUS'):env['P2_BUS']='1'
observer=os.getenv('P2_OBSERVER',str(D/'observer/stella-observer'));args=['xvfb-run','-a',observer,'-fullscreen','0','-vsync','0','-speed','8','-turbo',('1' if os.getenv('P2_TURBO') else '0'),'-video','software','-autopause','0','-plr.stats','0','-bs','F6','-ld','A' if mode=='expert' else 'B','-format','NTSC','-audio.enabled','1',str(rom)]
# Preserve raw stdout and compressed trace. End only after the actual completion marker.
with (out/'stdout.log').open('wb') as l, (out/'tia.log.gz').open('wb') as gz:
 z=subprocess.Popen(['gzip','-1'],stdin=subprocess.PIPE,stdout=gz)
 p=subprocess.Popen(args,env=env,stdout=l,stderr=z.stdin,start_new_session=True);z.stdin.close()
 t=time.monotonic();done=False
 try:
  while time.monotonic()-t<900:
   if (out/'complete.marker').exists():done=True;time.sleep(.35);break
   if p.poll() is not None:break
   time.sleep(.05)
 finally:
  import signal
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:p.wait(5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
  z.wait(timeout=20)
 status={'complete':done,'elapsed':time.monotonic()-t,'requested':n,'rom_sha':hashlib.sha256(rom.read_bytes()).hexdigest(),'observer_sha':hashlib.sha256(Path(observer).read_bytes()).hexdigest(),'args':args,'input_tape':tape,'fixture':fixture,'process_return':p.returncode}
 (out/'run.json').write_text(json.dumps(status,indent=2));print(out.name,status,flush=True)
 assert done and (out/'loaded.bin').read_bytes()==rom.read_bytes()
 if tape!='-':assert (out/'receipt.bin').read_bytes()==Path(tape).read_bytes()
