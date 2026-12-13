#!/usr/bin/env python3
"""Bounded input-only diagnostic generator. Starts from archived native or explicitly injected predecessor; never changes game RAM. One first step and two second-step choices."""
import argparse,sys,json,collections,concurrent.futures,hashlib,os
from pathlib import Path
import audit_domain as d
P=Path(__file__).resolve().parent;O=d.O;I=d.I;sys.path.insert(0,str(I));import full_model as f
f.m.configure('TI_frozen');assert hashlib.sha256(f.m.ROM).hexdigest()==hashlib.sha256(d.rom).hexdigest();f.m.configure=lambda v:None
JOY=(15,7,11,13,14,5,6,9,10)
# No alterations to state. FIRE $0C/$8C are measured bus values for the same input instruction, only sign is controller semantics.
def execute(raw,j,sw,fire):
 c,p,m=f.exec_('TI_frozen',raw,j,sw,fire);r=bytes(c.mem[128:256]);return r,m,p

def valid(r):
 h,p,t,u=d.flags(r);return dict(absolute=h,phase=p,conditional=t,unknown=u)
def anchor_cal(q):
 r,m,p=execute(bytes.fromhex(q['raw']),q['joy'],q['switch'],q['fire']);return dict(mode=q['mode'],frame=q['frame'],matched_ram=r.hex()==q['post'],matched_polls=(p[0],p[1])==(q['metrics']['vblank'],q['metrics']['overscan']),actual=q['metrics'],modeled=m,raw=q['raw'],post=r.hex(),actual_post=q['post'],joy=q['joy'],fire=q['fire'],switch=q['switch'])
def local_cal(q):
 raw=bytes.fromhex(q['raw']);r,m,p=execute(raw,q['old_joy'],q['switch'],12);r2,m2,p2=execute(r,q['old_joy'],q['switch'],12)
 return dict(id=q['id'],mode=q['mode'],matched_first=m==q['old_first'],matched_second=m2==q['old_second'],matched_first117=r[:117].hex()==q['old_succ'][:234],first=m,second=m2,actual_ti_successor=r.hex(),ti_post=r2.hex(),successor_flags=valid(r))
def branch(q):
 raw=bytes.fromhex(q['raw']);sw=q['switch'];anchor=q['id'];out=[]
 for j,pressed in [(j,p) for j in JOY for p in (0,1)]:
  first_action=[j,pressed];r,m,p=execute(raw,16*j+15,sw,12 if pressed else 140)
  for p2 in (0,1):
   second_action=[15,p2];r2,m2,pred=execute(r,255,sw,12 if p2 else 140)
   out.append(dict(id=anchor,mode=q['mode'],provenance=q['provenance'],anchor_raw=q['raw'],anchor_sha=d.sha(raw),first_action=first_action,second_action=second_action,first=m,second=m2,first_post=r.hex(),second_post=r2.hex(),first_flags=valid(r),second_flags=valid(r2),initial_flags=valid(raw)))
 return out

def pick(rows,n=16):
 # High VBLANK and OS, then a deterministic diverse sample across elapsed time.
 sel={}
 def take(seq,k):
  added=0
  for x in seq:
   if x['frame'] in sel:continue
   sel[x['frame']]=x;added+=1
   if added>=k:return
 take(sorted(rows,key=lambda x:(-x['metrics']['vblank'],x['frame'])),6);take(sorted(rows,key=lambda x:(-x['metrics']['overscan'],x['frame'])),4)
 # Ensure actual dual-live states and fresh attacks included whenever present.
 dual=[x for x in rows if all(d.get(bytes.fromhex(x['raw']),'HP',i)>0 for i in (0,1))]
 attack=[x for x in rows if d.get(bytes.fromhex(x['raw']),'Input')<128 and d.get(bytes.fromhex(x['raw']),'PrevFire')==0]
 take(sorted(dual,key=lambda x:(-x['metrics']['vblank'],x['frame'])),2);take(sorted(attack,key=lambda x:(-x['metrics']['vblank'],x['frame'])),2)
 for x in rows[::113]:
  if len(sel)>=n:break
  sel.setdefault(x['frame'],x)
 assert len(sel)==n
 return list(sel.values())

def main():
 nat=d.readj(O/'natural_anchor_receipts.json');selection=[];cal=[]
 for mode in ('normal','expert'):
  rows=[q for q in nat if q['mode']==mode];s=pick(rows);selection.extend([dict(q,id=f"{mode}:frame{q['frame']}",provenance='archived_native_start') for q in s]);a={q['frame']:q for q in s};a.update({q['frame']:q for q in rows[::29]});cal.extend(a.values())
 rawlocal=d.readj(I/'core/health/closure/audit/local_rr3.json');old=d.readj(I/'review/local36.json');local=[]
 for i,(r,q) in enumerate(zip(rawlocal,old)):
  assert (r['i'],r['mode'],r['mon'])==(q['i'],q['mode'],q['mon']);raw=bytes.fromhex(r['pre']);assert not any(d.flags(raw)[:3]);local.append(dict(id=f"local:{i}",mode=r['mode'],switch=127 if r['mode']=='expert' else 63,raw=r['pre'],old_joy=r['joy'],old_succ=r['succ'],old_first=q['results']['TI_frozen'][0],old_second=q['results']['TI_frozen'][1],provenance='injected_predecessor_compatible_not_proven'))
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as ex:
  cc=list(ex.map(anchor_cal,cal,chunksize=8));d.save('natural_model_calibration.json',cc);assert all(x['matched_ram'] and x['matched_polls'] for x in cc),[x for x in cc if not x['matched_ram'] or not x['matched_polls']];print('calibrated',len(cc),'native anchors all128 RAM and both phase polls',flush=True)
  lc=list(ex.map(local_cal,local,chunksize=4));d.save('local_calibration.json',lc);assert all(x['matched_first'] and x['matched_second'] and x['matched_first117'] for x in lc),[x for x in lc if not x['matched_first'] or not x['matched_second'] or not x['matched_first117']];print('local calibration',len(lc),flush=True)
  d.save('generator_anchors.json',selection+local);out=[]
  for q,v in zip(selection+local,ex.map(branch,selection+local,chunksize=1)):
   out.extend(v);print(q['id'],max(max(x['first']['vblank'],x['second']['vblank']) for x in v),flush=True)
 d.save('generator_results.json',out)
 summary={}
 for k in ('archived_native_start','injected_predecessor_compatible_not_proven'):
  r=[x for x in out if x['provenance']==k];first={ (x['id'],tuple(x['first_action'])):x for x in r};a=[(x['first'],x['first_flags']) for x in first.values()]+[(x['second'],x['second_flags']) for x in r];b=[m for m,v in a if m['vblank']>2600 or m['overscan']>2150];conf=[v for m,v in a if any(v[k] for k in ('absolute','phase','conditional'))];summary[k]=dict(anchors=len({x['id'] for x in r}),two_step_branches=len(r),unique_first=len(first),executed_frames=len(a),bad=len(b),max_vblank=max(m['vblank'] for m,v in a),max_os=max(m['overscan'] for m,v in a),predicate_conflicts=len(conf),nonlive_successors=sum(bool(v['unknown']) for m,v in a),first_over=sum(x['first']['vblank']>2600 for x in first.values()),second_over=sum(x['second']['vblank']>2600 for x in r))
 d.save('generator_summary.json',summary);print(json.dumps(summary,indent=2),flush=True)
 # Native reproduction tapes for the strongest model-derived path from each true native anchor pool.
 # H5_TAPE starts at the initialization boundary Tick0, then supplies input for frame3 onward.
 outt=O/'tapes';outt.mkdir(exist_ok=True);selected=[]
 for mode in ('normal','expert'):
  seq=d.rows(d.A/'native'/f'natural_{mode}_TI'/'tia.log');by={q['frame']:q for q in seq};cand=[x for x in out if x['mode']==mode and x['provenance']=='archived_native_start'];top=max(cand,key=lambda x:(x['second']['vblank'],x['first']['vblank'],x['second']['overscan']))
  n=int(top['id'].split('frame')[1]);tape=bytearray()
  for fr in range(3,n):
   q=by[fr];assert q['joy'] and d.get(q['post'],'Input') in (12,140);tape.extend((q['joy'][-1]>>4,int(d.get(q['post'],'Input')<128)))
  tape.extend(top['first_action']);tape.extend(top['second_action']);tape.extend((15,0)*5)
  (outt/f'{mode}.tape').write_bytes(tape);selected.append(dict(mode=mode,anchor_frame=n,first_frame=n,second_frame=n+1,record_limit=n+3,tape_sha256=d.sha(tape),expected=top))
 d.save('selected_native_branches.json',selected)
if __name__=='__main__':main()
