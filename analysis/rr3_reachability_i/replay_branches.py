"""Prepare immutable input tapes for native validation; no RAM fixtures or ROM changes."""
import json,sys,hashlib,subprocess,os,struct,concurrent.futures
from pathlib import Path
D=Path(__file__).resolve().parent; V=D.parent/'ver'; R=D/'replays';R.mkdir(exist_ok=True)
# Restore the previously qualified full session observer from known lean host by reversing only the trace-suppression edit.
for mode in ('normal','expert'):
 n='stella-expert-observer' if mode=='expert' else 'stella-observer'; b=bytearray((D/'lean'/n).read_bytes());off=0x6c0577;assert b[off:off+2]==b'\x83\x25';b[off:off+7]=bytes.fromhex('c6054f402c0000');p=R/n;p.write_bytes(b);p.chmod(0o755)
source=json.loads((D/'branch_results.json').read_text());best=max(source['branches'],key=lambda x:x['second'][0]);alt=max((q for q in source['branches'] if q['cut']==1 and q['alt'] and q['axe']),key=lambda x:x['second'][0]);actual=max(source['actual_dual_cuts'],key=lambda q:q['vb']); jobs=[]
for tag,q,branch in [('rr3_native_branch_max',best,True),('rr3_native_branch_alt',alt,True),('rr3_native_actual_max',actual,False)]:
 p=D/'natural'/q['lane'];info=json.loads((p/'run.json').read_text());start=info['tape_start'];b=bytearray((p/'commands.bin').read_bytes());n=q['frame'];idx=n-start-1;end=n+8
 if branch:b[2*idx:2*idx+4]=bytes([q['joy'],1,15,0]);expected=q['second'];target=n+1
 else:expected=[q['vb'],q['os']];target=n
 t=R/(tag+'.tape');t.write_bytes(b[:2*(end+1)]);jobs.append(dict(tag=tag,lane=q['lane'],source_frame=n,target=target,mode=info['mode'],seed=info['seed'],branch=branch,tape=str(t),expected=expected,pre=q.get('branch_pre',q.get('pre')),post=q['post'],expected_predecessor=q.get('predecessor'),end=end,tape_sha=hashlib.sha256(t.read_bytes()).hexdigest()))
(D/'replay_plan.json').write_text(json.dumps(jobs,indent=2));
def run(q):
 obs=R/('stella-expert-observer' if q['mode']=='expert' else 'stella-observer');env=dict(os.environ,P2_TURBO='1',P2_LIGHT='1',P2_OBSERVER=str(obs),H5_TAPE=q['tape'],NEW_SEED=str(q['seed']));args=['python','run.py',str(V/'src/mask/build/TheCabin_NTSC_F6.bin'),q['tag'],str(q['end']),q['mode'],'-','-']
 with (R/(q['tag']+'.log')).open('wb') as l:rc=subprocess.call(args,cwd=V,env=env,stdout=l,stderr=subprocess.STDOUT)
 print(q['tag'],rc,flush=True);return rc
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e: results=list(e.map(run,jobs))
assert all(x==0 for x in results),results
