#!/usr/bin/env python3
"""Replay one final ROM case at normal speed; correlate actual SDL submission."""
from pathlib import Path
import sys,json,os,subprocess,hashlib,shutil
from PIL import Image
R=Path(__file__).resolve().parents[1];d=R/'evidence/stella-sdl-normal';d.mkdir(exist_ok=True);p=d/'pixels';p.mkdir(exist_ok=True)
original=next(q for q in json.loads((R/'evidence/stella/commands.json').read_text()) if q['name']=='f0-v0-middle')
raw=[list(map(int,l.split())) for l in (R/'evidence/stella/f0-v0-middle/inputs.txt').read_text().splitlines()]
raw=raw[:44]+[[0,15,0,0,0,0] for _ in range(100)]+raw[44:]+[[0,15,0,0,0,0] for _ in range(100)]
for i,row in enumerate(raw):row[0]=i
(d/'inputs.txt').write_text('\n'.join(' '.join(map(str,row)) for row in raw)+'\n')
for old in p.glob('surface-*'):old.unlink()
env=dict(os.environ)
for k in list(env):
 if k.startswith(('CABINCUT_','PACHINKO_','CABIN13_')):del env[k]
env.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',LD_LIBRARY_PATH='/workspace/toolchain/root/usr/lib/x86_64-linux-gnu',CABINCUT_INPUT=str(d/'inputs.txt'),CABINCUT_PIXELS=str(p),CABINCUT_SURFACE=str(p),CABINCUT_STOP=str(len(raw)),CABINCUT_TRACE=str(R/'evidence/stella/trace-points.txt'))
cmd=[sys.argv[1],'-basedir',str(d/'config'),'-video','software','-turbo','0','-speed','100','-vsync','0','-autopause','0','-fullscreen','0','-plr.ramrandom','0','-dev.settings','0','-bs','F6','-format','NTSC','-vcenter','8','-audio.enabled','0',str(R/'build/TheCabin_NTSC_F6.bin')]
with (d/'raw.log').open('w') as log:result=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=15)
assert result.returncode==0
rows=[]
index={}
for capture in p.glob('frame-*.tia'):
 index.setdefault(hashlib.sha256(capture.read_bytes()).hexdigest(),[]).append(int(capture.stem.split('-')[1]))
for target,tag in [(148,'before'),(152,'after')]:
 available=[]
 for capture in p.glob('surface-*.tia'):
  sf=int(capture.stem.split('-')[1]);digest=hashlib.sha256(capture.read_bytes()).hexdigest()
  matches=[n for n in index.get(digest,[]) if (45<=n<=148 if tag=='before' else n>=150)]
  if matches:available.append((sf,min(matches,key=lambda n:abs(n-sf))))
 assert available,tag
 f,source_frame=min(available,key=lambda pair:abs(pair[0]-target))
 tia=(p/f'frame-{source_frame:05d}.tia').read_bytes();submitted=(p/f'surface-{f:05d}.tia').read_bytes();assert tia==submitted
 ppm=p/f'surface-{f:05d}.ppm';im=Image.open(ppm);im.resize((im.width*4,im.height*2),Image.Resampling.NEAREST).save(R/'evidence'/f'SDL-surface-{tag}.png')
 rows.append({'render_call_frame':f,'source_completed_frame':source_frame,'requested_frame':target,'tia_source_sha256':hashlib.sha256(tia).hexdigest(),'submitted_texture_source_sha256':hashlib.sha256(submitted).hexdigest(),'source_bytes_identical':True,'surface_ppm_sha256':hashlib.sha256(ppm.read_bytes()).hexdigest(),'note':'Pixel identity chooses source frame; render counter is not assumed equal to completed-frame counter.'})
record={'command':cmd,'exit_code':result.returncode,'rom_sha256':hashlib.sha256((R/'build/TheCabin_NTSC_F6.bin').read_bytes()).hexdigest(),'stella_sha256':hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),'env':{k:v for k,v in env.items() if k.startswith(('CABINCUT_','SDL_')) or k=='LD_LIBRARY_PATH'},'correlations':rows,'scope':'Normal speed SDL software rendering, dummy video backend. Copies of submitted surface, not a desktop screenshot.'}
(d/'commands-and-correlation.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(rows,indent=2))
