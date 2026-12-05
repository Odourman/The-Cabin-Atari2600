"""Fresh readback of stock G6 via the separately built Stella 6.7.1 observer."""
import argparse,gzip,json,os,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('core',type=Path);p.add_argument('rom',type=Path);p.add_argument('out',type=Path)
p.add_argument('--fixture',type=Path);p.add_argument('--press',action='store_true')
p.add_argument('--tape',type=Path);p.add_argument('--frames',type=int,default=14)
p.add_argument('--pf',action='store_true')
a=p.parse_args()
out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
env=os.environ.copy()
env.update(SDL_VIDEODRIVER=env.get('CABIN_VIDEO_BACKEND','dummy'), SDL_AUDIODRIVER='dummy',
 THECABIN_TIA_TRACE='1',CABIN_TIMER_FIRST_ONLY='1',CABIN_NATIVE_AUDIO=str(out/'audio.s16'),
 CABIN_NATIVE_FRAMES=str(out/'frames.gz'),CABIN_P1_MASK=str(out/'p1.gz'),CABIN_RECORD_LIMIT=str(a.frames))
if a.pf:env['RC1_REGISTERS']='1'
if not a.tape:env['CABIN_INPUT_RECORD']=str(out/'actual-input.bin')
if a.fixture:
    assert not a.tape
    env.update(CABIN_FIXTURE_FILE=str(a.fixture.resolve()),PACH_WITNESS_INPUT='1',
        CABIN_INPUT_RECORD=str(out/'actual-input.bin'))
    if a.press:env['PACH_WITNESS_PRESS']='1'
if a.tape:env['CABIN_INPUT_REPLAY']=str(a.tape.resolve())
cmd=[a.core.resolve(),'-fullscreen','0','-vsync','0','-video','software','-audio.enabled','0',
     '-autopause','0','-bs','F6','-ld','A',a.rom.resolve()]
with (out/'tia.log').open('wb') as log,(out/'stella.stdout').open('wb') as stdout:
    proc=subprocess.Popen(cmd,cwd=out,env=env,stdout=stdout,stderr=log)
    started=time.monotonic();cursor=0
    try:
        with (out/'tia.log').open('rb') as tail:
            while time.monotonic()-started<180:
                lines=tail.read()
                if b'CABIN_MASK_COMPLETE' in lines: break
                if b'CABIN_INPUT_MISMATCH' in lines or proc.poll() is not None:
                    raise RuntimeError(f'Stella stopped before capture: {out}')
                time.sleep(.04)
            else:raise TimeoutError(out)
    finally:
        if proc.poll() is None:proc.terminate()
        proc.wait(timeout=10)
records={};polls=[];fixtures=[];visible=None
for line in (out/'tia.log').read_text().splitlines():
    if line.startswith('GR_VISIBLE,'):visible=line.split(',')[1]
    if line.startswith('HEALTH_TIMINT,'):polls.append(list(map(int,line.split(',')[1:])))
    if line.startswith('CABIN_FIXTURE,'):fixtures.append(int(line.split(',')[1]))
    if line.startswith('CABIN_FRAME,'):
        _,n,sc,ram=line.split(',')
        records[int(n)]={'scanlines':int(sc),'polls':polls,'ram':ram,'visible':visible}
        polls=[];visible=None
assert max(records)>=a.frames
if a.fixture:
    assert fixtures==[11],fixtures
else:
    assert not fixtures
for name in ('frames.gz','p1.gz'):
    with gzip.open(out/name,'rb') as f:
        while f.read(65536): pass
(out/'polls.json').write_text(json.dumps({n:r for n,r in records.items() if n<=a.frames},indent=2))
if a.fixture: print({n:[records[n]['scanlines'],[p[1:] for p in records[n]['polls']]] for n in (11,12)})
else: print({'count':a.frames,'tail':[(n,[p[1] for p in records[n]['polls']]) for n in range(a.frames-3,a.frames+1)]})
