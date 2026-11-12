#!/usr/bin/env python3
"""Bounded, complete input files; patched Stella observes ROM, TIA, RIOT only."""
from pathlib import Path
import json,re,os,subprocess,hashlib,time,sys
R=Path(__file__).resolve().parents[1];OUT=R/'evidence/stella';OUT.mkdir(parents=True,exist_ok=True)
STELLA=Path(sys.argv[1]);LIBS='/workspace/toolchain/root/usr/lib/x86_64-linux-gnu'
syms=[]
for bank,names in [(0,['Frame','InputLine','PositionP0','PositionP0','PrepareRaster','AfterRender','AfterVines','AfterDiagRender','OverscanTimerStarted','VBlankTimerStarted','RenderStart']),(2,['VineLogic','DiagnosticTransaction','DiagMasks','AtomicCut','DiagCutDone','TopKernel'])]:
 s={m[1]:int(m[2],16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]+)',(R/f'build/bank{bank}.sym').read_text(),re.M)}
 for n in sorted(set(names)):
  if n in s:syms.append(f'{bank} {s[n]:04x} {n}')
(OUT/'trace-points.txt').write_text('\n'.join(syms)+'\n')
fixture=json.loads((R/'tools/fixtures.json').read_text());tops=[46,54,62,70,78,106,114,122,130,138]
scenarios=[]
for f in [0,1,2,4]:
 for o,p in enumerate(fixture['paths'][f]):
  for tag,i in [('root',0),('middle',len(p)//2),('tip',len(p)-1)]:
   if f==4 and tag!='root':continue
   scenarios.append((f'f{f}-v{o}-{tag}',f,o,i,p[i]))
scenarios += [(n,0,-1,-1,None) for n in ['miss','two-cuts','collision','hold-fire','game-reset']] + [('empty-regrow',3,-1,-1,None)]
commands=[]
for name,f,o,cut,cell in scenarios:
 d=OUT/name;d.mkdir(exist_ok=True);pixels=d/'pixels';pixels.mkdir(exist_ok=True)
 inputs=[]
 def add(n,joy=15,fire=0,select=0,reset=0,rightA=0):
  for _ in range(n):inputs.append([len(inputs),joy,fire,select,reset,rightA])
 add(8)
 for _ in range(f):add(2,select=1);add(2)
 add(4)
 tx,ty=(48+4*cell[0],tops[cell[1]]) if cell else (28,90)
 add(abs(tx-76),joy=7 if tx>76 else 11);add(abs(ty-90),joy=13 if ty>90 else 14)
 add(4);fireframe=len(inputs)
 if name!='empty-regrow':add(2,fire=1)
 add(220 if name in ['f0-v0-root','f0-v1-root','empty-regrow'] else 8)
 if name in ['two-cuts','collision','hold-fire','game-reset']:
  inputs=[];add(12)
  if name=='collision':
   add(4,joy=11);add(28,joy=14);add(4);add(20,joy=7,rightA=1);add(4,rightA=1)
   add(8,joy=7);fireframe=len(inputs);add(2,fire=1);add(8,joy=11);add(20,joy=7,rightA=1);add(8,rightA=1)
  else:
   add(4,joy=7);add(28,joy=14);add(4);fireframe=len(inputs);add(12 if name=='hold-fire' else 2,fire=1);add(4)
   if name=='two-cuts':add(60,joy=13);add(2,fire=1);add(180)
   elif name=='game-reset':add(2,reset=1);add(20)
   else:add(10)

 path=d/'inputs.txt';path.write_text('\n'.join(' '.join(map(str,q)) for q in inputs)+'\n')
 env=dict(os.environ)
 for k in list(env):
  if k.startswith(('PACHINKO_','CABIN13_','CABINCUT_')):del env[k]
 env.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',LD_LIBRARY_PATH=LIBS,CABINCUT_INPUT=str(path),CABINCUT_TRACE=str(OUT/'trace-points.txt'),CABINCUT_PIXELS=str(pixels),CABINCUT_STOP=str(len(inputs)))
 if name=='f0-v0-middle':env['CABINCUT_SURFACE']=str(pixels)
 cmd=[str(STELLA),'-basedir',str(d/'config'),'-fullscreen','0','-vsync','0','-turbo','1','-video','software','-autopause','0','-plr.ramrandom','0','-dev.settings','0','-bs','F6','-format','NTSC','-audio.enabled','0',str(R/'build/TheCabin_NTSC_F6.bin')]
 with (d/'raw.log').open('w') as log:r=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=25)
 assert r.returncode==0,(name,r.returncode)
 commands.append({'stella_sha256':hashlib.sha256(STELLA.read_bytes()).hexdigest(),'rom_sha256':hashlib.sha256((R/'build/TheCabin_NTSC_F6.bin').read_bytes()).hexdigest(),'name':name,'fixture':f,'owner':o,'cut_index':cut,'cell':cell,'fire_input_frame':fireframe if name!='empty-regrow' else None,'command':cmd,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'exit':r.returncode,'frames':len(inputs),'env':{k:v for k,v in env.items() if k.startswith('CABINCUT_') or k.startswith('SDL_') or k=='LD_LIBRARY_PATH'}})
 print(name,len(inputs),flush=True)
(OUT/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
