from pathlib import Path
import json,concurrent.futures,subprocess
from campaign import run
D=Path(__file__).parent.resolve()
source=D.parent/'core/intwork'
chosen={'expert_control','normal_control','normal_control_nobus','normal_plant_both','expert_dual_both_hit','normal_respawn0','expert_respawn1','expert_regrow_held','expert_held_start','normal_late_contact_dual'}
jobs=[]
for stage in ['base','integrated']:
    js=[]
    for o in json.loads((source/f'jobs5_{stage}.json').read_text()):
        key=o['name'].split('_',1)[1]
        if 'adapted_' not in key and key not in chosen: continue
        j=dict(o,tape=str(D/'tapes'/Path(o['tape']).name),fixture=str(D/'fixtures'/Path(o['fixture']).name) if o['fixture']!='-' else '-')
        assert Path(j['tape']).exists() and (j['fixture']=='-' or Path(j['fixture']).exists())
        js.append(j)
    (D/f'jobs5_{stage}.json').write_text(json.dumps(js,indent=2))
    jobs+=js
def run_scan(j):
    name,rc=run(j)
    assert rc==0,(name,rc)
    p=D/'runs'/name
    subprocess.run([str(D/'scan3'),str(p/'tia.log.gz'),str(p/'loaded.bin'),str(D/'scans3'/(name+'.csv')),'1'],check=True)
    if j['bus']:
        subprocess.run([str(D/'scan4'),str(p/'tia.log.gz'),str(D/'scans3'/(name+'.bus4.csv')),j['arm']],check=True)
    return name,rc
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex: results=list(ex.map(run_scan,jobs))
(D/'replay_results.json').write_text(json.dumps(results,indent=2))
