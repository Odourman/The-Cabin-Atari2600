#!/usr/bin/env python3
"""Fresh native bounded replay, exact TI, no fixtures. Require new official SMOKE_PASS first."""
import os,subprocess,sys,json,concurrent.futures,hashlib,shutil
from pathlib import Path
import audit_domain as d
P=Path(__file__).resolve().parent;O=d.O;runner=P/'native_runner';assert 'SMOKE_PASS' in (P/'smoke.log').read_text();rom=d.TI/'build/TheCabin_NTSC_F6.bin';obs=d.I/'core/observer/stella-observer';assert d.sha(obs.read_bytes())=='2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c'
def go(job):
 name,mode,tape,n=job;env=os.environ.copy();env.update(P2_TURBO='1',P2_LIGHT='1',P2_OBSERVER=str(obs),POLICY=mode,NEW_SEED='987654321',H5_TAPE=str(tape));env.pop('CABIN_FIXTURE_FILE',None)
 with (P/(name+'.log')).open('wb') as l:
  r=subprocess.run(['python',str(runner/'run.py'),str(rom),name,str(n),'normal','-','-'],env=env,stdout=l,stderr=subprocess.STDOUT,timeout=240)
 if r.returncode:raise RuntimeError((name,r.returncode))
 p=runner/'runs'/name;assert (p/'loaded.bin').read_bytes()==d.rom;assert (p/'complete.marker').exists();x=d.rows(p/'tia.log.gz');assert len(x)==n and not any(q['fixture'] for q in x);print(name,'native complete',len(x),flush=True);return (name,mode,x)
def main():
 src=d.I/'core/dev/raw_research/continuation/runs/timing_repro_final_A_normal_P04_704151/commands.bin';t=O/'tapes';t.mkdir(exist_ok=True);shutil.copyfile(src,t/'original_no_fixture.tape')
 sels=d.readj(O/'selected_native_branches.json');jobs=[('original_no_fixture','normal',t/'original_no_fixture.tape',1255)]+[(s['mode']+'_natural_branch',s['mode'],t/(s['mode']+'.tape'),s['record_limit']) for s in sels]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:res=list(ex.map(go,jobs))
 rows=[];summary={}
 for name,mode,x in res:
  scored=[];conf=[]
  for q in x[3:]:
   assert len(q['poll'])==2,(name,q['frame'],q['poll']);met=dict(vblank=q['poll'][0][1],overscan=q['poll'][1][1],lines=q['lines'],bit7=bool((q['poll'][0][3]|q['poll'][1][3])&128))
   if d.get(q['pre'],'InitFlag')==1 and d.get(q['pre'],'Dead')==0:
    z=d.classify(q['pre'],'natural_native',met,mode,q['frame']);z['lane']=name;rows.append(z)
    if z['classification']!='OBSERVED_NATURAL':conf.append(z)
   scored.append(met)
  summary[name]=dict(mode=mode,frames=len(x),mature=len(scored),bad=sum(y['vblank']>2600 or y['overscan']>2150 or y['lines']!=262 or y['bit7'] for y in scored),max_vblank=max(y['vblank'] for y in scored),max_os=max(y['overscan'] for y in scored),max_lines=max(y['lines'] for y in scored),predicate_conflicts=len(conf),fixture_count=0)
  if name.endswith('_natural_branch'):
   s=next(z for z in sels if z['mode']==mode);n=s['anchor_frame'];by={q['frame']:q for q in x};exp=s['expected'];a,b=by[n],by[n+1];old={q['frame']:q for q in d.rows(d.A/'native'/f'natural_{mode}_TI'/'tia.log')}
   # Validate entire untouched prefix and exact selected anchor + two actual successors.
   pre_prefix=[k for k in range(3,n) if by[k]['post']!=old[k]['post'] or by[k]['poll'][0][1]!=old[k]['poll'][0][1] or by[k]['poll'][1][1]!=old[k]['poll'][1][1]]
   actual=[dict(frame=q['frame'],pre=q['pre'].hex(),post=q['post'].hex(),polls=q['poll'],joy=q['joy'],sw=q['sw'],lines=q['lines']) for q in (a,b)]
   proof=dict(prefix_mismatches=pre_prefix,anchor_all128=a['pre'].hex()==exp['anchor_raw'],first_all128=a['post'].hex()==exp['first_post'],second_all128=b['post'].hex()==exp['second_post'],first_polls=[a['poll'][0][1],a['poll'][1][1]]==[exp['first']['vblank'],exp['first']['overscan']],second_polls=[b['poll'][0][1],b['poll'][1][1]]==[exp['second']['vblank'],exp['second']['overscan']],actual=actual)
   summary[name]['branch_proof']=proof
  else:
   q=next(z for z in x if z['frame']==1240);summary[name]['frame1240']=dict(pre=q['pre'].hex(),post=q['post'].hex(),polls=q['poll'],lines=q['lines']);summary[name]['different_history']='No seed/RAM fixture; not a reproduction of historical injected witness.'
 d.save('fresh_native_summary.json',summary);d.save('fresh_native_classification.json',rows);print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
