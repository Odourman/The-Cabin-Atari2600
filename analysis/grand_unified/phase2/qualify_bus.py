from pathlib import Path
import subprocess,os,json,gzip,collections,hashlib
D=Path(__file__).resolve().parent
s=(D/'bus_probe/probe.asm').read_text().replace('org $F0FC','org $F0FA').replace('org $F110','org $F150').replace('        org $F0FA','        org $F050\n        byte DUMMY\n        org $F0FA').replace('byte $93','byte DUMMY').replace('        org $FFFA','        org $F610\n        byte LIVE\n        org $FFFA')
for name,dummy,live in [('control',0x93,0x71),('dummy_changed',0x6C,0x71),('live_changed',0x93,0x8E)]:
 p=D/'bus_probe'/name;p.mkdir(exist_ok=True);(p/'probe.asm').write_text(s);rom=b''
 for b in range(4):
  subprocess.run(['/mnt/data/phase2/kit/kit/bin/dasm','probe.asm',f'-DBANK={b}',f'-DDUMMY={dummy}',f'-DLIVE={live}','-f3',f'-obank{b}.bin',f'-lbank{b}.lst'],cwd=p,check=True,stdout=subprocess.DEVNULL);rom+=(p/f'bank{b}.bin').read_bytes()
 assert len(rom)==16384;(p/'probe.bin').write_bytes(rom)
 env=dict(os.environ,P2_BUS_ALL='1',P2_OBSERVER=str(D/'observer2/stella-observer'))
 subprocess.run(['python',str(D/'native_run.py'),str(p/'probe.bin'),'bus_'+name,'4','normal','-'],env=env,check=True)
result={}
for name in ['control','dummy_changed','live_changed']:
 p=D/'runs'/('bus_'+name);rows=[];ram=[]
 with gzip.open(p/'tia.log.gz','rt') as f:
  for l in f:
   q=l.strip().split(',')
   if q[0] in ('P2_BUS_R','P2_BUS_W') and len(q)==15 and int(q[1])<500:
    rows.append([q[0],int(q[1])-int(q[2]),int(q[3]),q[4],q[5],q[6],q[7]])
   elif q[0]=='CABIN_FRAME':ram.append(q[3])
 # actual reads must be recorded before comparing final state; observer may start at boot
 result[name]={'rows':rows,'ram':ram}
 def has(pc,addr,offset,value=None):return any(r[0]=='P2_BUS_R' and r[3]==pc and r[4]==addr and r[1]==offset and (value is None or r[5]==f'{value:02x}') for r in rows)
 assert has('f0fc','f050',4,0x6C if name=='dummy_changed' else 0x93), (name,'branch dummy',rows)
 assert has('f015','f510',4,0x6C if name=='dummy_changed' else 0x93)
 assert has('f015','f610',5,0x8E if name=='live_changed' else 0x71)
 assert has('f024','f510',5,0x6C if name=='dummy_changed' else 0x93)
 assert has('f024','f610',6,0x8E if name=='live_changed' else 0x71)
 # writes of loaded value prove actual data dependency
 assert any(r[0]=='P2_BUS_W' and r[4] in ('0082','0083','82','83') and r[5]==('8e' if name=='live_changed' else '71') for r in rows)
assert result['control']['ram']==result['dummy_changed']['ram']
assert result['control']['ram']!=result['live_changed']['ram']
(D/'bus_probe_controls.json').write_text(json.dumps(result,indent=2));print('PASS: cross-page branch and indexed and indirect dummy vs live read controls')
