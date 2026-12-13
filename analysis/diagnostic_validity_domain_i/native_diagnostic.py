#!/usr/bin/env python3
"""Finite diagnostic replays from exact archived compatible starts. Never call injected starts natural."""
import audit_domain as d
import os,subprocess,sys,json,concurrent.futures,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;O=d.O;runner=P/'native_runner';assert 'SMOKE_PASS' in (P/'smoke.log').read_text();rom=d.TI/'build/TheCabin_NTSC_F6.bin';obs=d.I/'core/observer/stella-observer';assert d.sha(obs.read_bytes())=='2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c';sys.path.insert(0,str(d.I));import full_model as f
f.m.configure('TI_frozen');f.m.configure=lambda v:None

def run(job):
 name,mode,tape,fixture,expect=job;env=os.environ.copy();env.update(P2_TURBO='1',P2_LIGHT='1',P2_OBSERVER=str(obs),POLICY=mode,NEW_SEED='987654321',H5_TAPE=str(tape));env.pop('CABIN_FIXTURE_FILE',None)
 with (P/(name+'.log')).open('wb') as l:
  x=subprocess.run(['python',str(runner/'run.py'),str(rom),name,'20','normal','-',str(fixture)],env=env,stdout=l,stderr=subprocess.STDOUT,timeout=240)
 if x.returncode:raise RuntimeError((name,x.returncode))
 p=runner/'runs'/name;assert (p/'loaded.bin').read_bytes()==d.rom and (p/'complete.marker').exists();x=d.rows(p/'tia.log.gz');assert len(x)==20;print(name,'native complete',flush=True);return (name,mode,x,expect)

def main():
 t=O/'tapes';jobs=[];gen=d.readj(O/'generator_results.json');diag=d.readj(O/'classifications2352.json');selection=[]
 for mode in ('normal','expert'):
  a=max((q for q in gen if q['mode']==mode and q['provenance'].startswith('injected')),key=lambda q:q['second']['vblank']);name=mode+'_local_successor';tape=t/(name+'.tape');fix=t/(name+'.bin');tape.write_bytes(bytes([15,0])*8+bytes(a['first_action'])+bytes(a['second_action'])+bytes([15,0])*12);fix.write_bytes(bytes.fromhex(a['anchor_raw'])[:117]);exp=[dict(frame=11,id=a['id']+':pre',raw=a['anchor_raw'],metrics=a['first'],post=a['first_post'],fixture=True),dict(frame=12,id=a['id']+':succ',raw=a['first_post'],metrics=a['second'],post=a['second_post'],fixture=False)];jobs.append((name,mode,tape,fix,exp))
  a=[q for q in diag if q['mode']==mode and q['classification']=='COMPATIBLE_NOT_PROVEN' and q['metrics']['vblank']>2600];name=mode+'_compatible_mass';tape=t/(name+'.tape');fix=t/(name+'.bin');tape.write_bytes(bytes([15,0])*24);fix.write_bytes(b''.join(bytes.fromhex(q['raw'])[:117] for q in a));exp=[dict(frame=11+i,id=q['id'],raw=q['raw'],metrics=q['metrics'],fixture=True) for i,q in enumerate(a)];jobs.append((name,mode,tape,fix,exp))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:res=list(ex.map(run,jobs))
 out=[]
 for name,mode,rows,expected in res:
  assert sum(q['fixture'] for q in rows)==sum(q['fixture'] for q in expected)
  for q in expected:
   x=rows[q['frame']-1];assert x['fixture']==q['fixture'];raw=x['pre'];assert raw[:117].hex()==q['raw'][:234];assert len(x['poll'])==2
   sw=x['sw'][-1];joy=x['joy'][-1] if x['joy'] else 255;fire=d.get(x['post'],'Input');c,p,m=f.exec_('TI_frozen',raw,joy,sw,fire);r=bytes(c.mem[128:256]);assert r==x['post'] and p[:2]==tuple(y[1] for y in x['poll']);assert [m['vblank'],m['overscan']]==[q['metrics']['vblank'],q['metrics']['overscan']];assert not any(d.flags(raw)[:3]);
   out.append(dict(lane=name,mode=mode,id=q['id'],frame=x['frame'],fixture=x['fixture'],raw=raw.hex(),post=r.hex(),source_raw=q['raw'],source_post=q.get('post'),source_post117_match=(r[:117].hex()==q['post'][:234]) if 'post'in q else None,actual_polls=x['poll'],vblank=p[0],overscan=p[1],lines=x['lines'],bit7=bool((x['poll'][0][3]|x['poll'][1][3])&128),all128_model_native=True,flags=d.flags(raw),actual_joy=joy,actual_switch=sw,actual_fire=fire))
 all_frames={}
 for name,mode,rows,expected in res:
  all_frames[name]=[dict(frame=q['frame'],vblank=q['poll'][0][1],overscan=q['poll'][1][1],lines=q['lines'],bit7=bool((q['poll'][0][3]|q['poll'][1][3])&128),fixture=q['fixture']) for q in rows[3:]]
 d.save('fresh_diagnostic_all_frames.json',all_frames)
 d.save('fresh_diagnostic_native.json',out);print(json.dumps([{k:v for k,v in x.items() if k not in ('raw','post','source_raw','source_post')} for x in out],indent=2),flush=True)
if __name__=='__main__':main()
