"""Read-only arithmetic feasibility; no assembled or patched ROM."""
import sys,json,collections,math,contextlib,io
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'audit'));import model as m
with contextlib.redirect_stdout(io.StringIO()):import geometry as g
r=g.r; paths=json.loads((D.parent/'dev/src/mask/catalog.json').read_text())['paths'];assert len(paths)==16
rng=lambda v:(v>>1)^(0xb4 if v&1 else 0)
def lcp(a,b):
 return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
rows=[];counts=collections.Counter();savings=collections.Counter();cases=[]
for p,path in enumerate(paths):
 off=r(1,'AltOffset',p);i=off;row=[]
 while r(1,'AltRows',i):
  t=r(1,'AltRows',i);mask=r(1,'AltRows',i+1);assert mask and not mask&(1<<(p&7));row.append((t,mask));i+=2
 rows.append(row)
 for L in range(len(path)+1):
  eligible=[j for j in range(8) if j!=(p&7) and lcp(path,paths[(p&8)+j])>=L];mask=sum(1<<j for j in eligible)
  old=0
  for t,v in row:
   if L<t:old=v
  assert old==mask,(p,L,old,mask)
  code=mask.bit_length()-1 if mask.bit_count()==1 else mask
  if mask.bit_count()>1:assert code>=8
  for rand in range(256):
   newrand=rng(rand);start=newrand&7;order=[(start+i)&7 for i in range(8)];expected=next((j for j in order if j in eligible),p&7);got=expected if not mask else code if code<8 else next(j for j in order if code&(1<<j));assert got==expected
   typ='no_alt' if not mask else 'singleton' if code<8 else 'multi';save=0 if not mask else 15+14*order.index(expected) if code<8 else -4
   counts[typ]+=1;savings[save]+=1
   if p==15 and L==15 and rand==7:cases.append(dict(path=p,length=L,rand=rand,next_rng=newrand,start=start,mask=mask,ordinal=got,saving=save))
# Confirm actual trace timing, not a modified instruction stream.
tr=json.loads((D.parent/'audit/rr3_trace.json').read_text());s=m.S[1];t0=next(q[3] for q in tr if q[0]==1 and q[1]==s['AltLoop']);t1=next(q[3] for q in tr if q[0]==1 and q[1]==s['AltFound']);assert t1-t0==108
# Exact dictionary-based half-plane proof, after reflection normalization.
maxsum=-1;hit=reject=total=0
for y in range(84):
 for phase in range(3):
  for dy in range(-18,8):
   mask=g.axe(y,phase,dy)
   for idx in range(15):
    total+=1;h=bool(mask&(1<<idx));z=idx+dy+18>=36;hit+=h;reject+=z
    assert not(h and z)
    if h:maxsum=max(maxsum,idx+dy+18)
assert maxsum==35
# Conditional time projection. Absolute CPU work vs snapped release.
arrival,release=2152,2193
proj=[]
for name,save in [('singleton',113),('singleton_sync',115),('singleton_sync_y',121),('primary_with_y_retention',125),('plus_halfplane',172),('plus_rect_reuse_interior',156)]:
 a=arrival-save;rel=release+76*math.ceil((a-release)/76);vb=2697+rel-release;proj.append(dict(name=name,work_saved=save,arrival=a,release=rel,vb=vb,margin=2600-vb,arrival_slack=rel-a))
out=dict(path_lengths=list(map(len,paths)),rows=rows,entries=sum(map(len,rows)),singleton_entries=sum(v.bit_count()==1 for row in rows for _,v in row),min_multi=min(v for row in rows for _,v in row if v.bit_count()>1),cases=sum(counts.values()),classes=counts,savings=savings,witness=cases,loop_cycles=t1-t0,halfplane=dict(tests=total,hit=hit,reject=reject,max_hit_sum=maxsum,false_rejects=0,witness_sum=[19,39],inline_net_saving=47,inline_bytes=9),sync_sign_savings=2,showaxe_y_savings=6,retain_y_over_random=dict(work_saved=4,bytes_saved=3,multi_combined_delta=0),conditional_rect_reuse=dict(original_jsr_span=61,skipgrow_check=5,width_height_check=10,copy_raw_xy=12,jump=3,work_saved=31,placement_open=True),projections=proj)
(D/'repair_results.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
