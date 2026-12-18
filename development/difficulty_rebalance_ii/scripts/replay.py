from pathlib import Path
import concurrent.futures as C,json,subprocess as S,sys,os
N=Path(__file__).resolve().parent; W=N.parent; CORE=W/'inputs/core'
cases=json.loads((CORE/'evidence/input-map.json').read_text())
arms=[('base','P2MC'),('new','rebalance')]
jobs=[]
for a,rom in arms:
 for j in cases:
  jobs.append((a,rom,j))
def run(job):
 a,r,j=job
 name=a+'_'+j['name'];p=N/'runs'/name;t=CORE/j['tape'];f=CORE/j['fixture']
 assert t.is_file() and f.is_file()
 env=dict(os.environ,PATH=str(W/'inputs/iv/host-x11')+':'+os.environ['PATH'],P2_TURBO='1',P2_LIGHT='1',P2_OBSERVER=str(N/'observer'),NEW_SEED='987654321',POLICY=j['mode'],H5_TAPE=str(t),H5_TAPE_TICK='255')
 if j['bus']:env['P2_BUS_ALL']='1'
 if not (p/'complete.marker').exists():
  with (N/'logs'/f'{name}.log').open('wb') as l:
   S.run([sys.executable,N/'run.py',W/'runs'/r/'build/TheCabin_NTSC_F6.bin',name,str(j['n']),j['mode'],'-',f],stdout=l,stderr=S.STDOUT,check=True,env=env,timeout=140)
 with (N/'scans3'/f'{name}.csv').open('wb') as o:
  S.run([N/'scan3',p/'tia.log.gz',p/'loaded.bin','/dev/stdout','1'],check=True,stdout=o)
 print(name,'PASS',flush=True)
with C.ThreadPoolExecutor(5) as pool:list(pool.map(run,jobs))
