from pathlib import Path
import json,concurrent.futures,subprocess,os,sys
D=Path(__file__).parent.resolve()
js=[]
for j in json.loads((D.parent/'core/intwork/jobs5_ui.json').read_text()):
    j['tape']=str(D/'tapes'/f"ui_{j['mode']}.bin");js.append(j)
(D/'jobs5_ui.json').write_text(json.dumps(js,indent=2))
def task(j):
    env=dict(os.environ,P2_TURBO='1',P2_LIGHT='1',P2_OBSERVER=str(D/'observer'),NEW_SEED='987654321')
    with (D/'logs'/f"{j['name']}.log").open('wb') as l:
        subprocess.run([sys.executable,str(D/'run.py'),str(D/j['arm']/'build/TheCabin_NTSC_F6.bin'),j['name'],str(j['n']),j['mode'],j['tape']],env=env,stdout=l,stderr=subprocess.STDOUT,check=True)
    p=D/'runs'/j['name']; subprocess.run([str(D/'scan3'),str(p/'tia.log.gz'),str(p/'loaded.bin'),str(D/'scans3'/(p.name+'.csv')),'1'],check=True)
    print(p.name,'PASS',flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: list(ex.map(task,js))
