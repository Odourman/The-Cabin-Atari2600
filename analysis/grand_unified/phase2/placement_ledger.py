from pathlib import Path
from collections import Counter
import csv,json,itertools
D=Path(__file__).parent
old=json.loads((D/'variants.json').read_text());new=json.loads((D/'resume_variants.json').read_text());cfg=json.loads((D/'static_cfg.json').read_text());reachable=[set(int(a,16) for a in q) for q in cfg['reachable_addresses']]
regions=[]
for v in old:
 if v['mode']=='xor':regions.append((v['region'],v['bank'],v['start'],v['end'],'42-lane: XOR directed + random natural'))
for v in new:
 if v['name'] not in ('cool_fast','cool_neutral','edge_early'):
  assert len(v['fragments'])==1;a,z=v['fragments'][0];assert not reachable[v['bank']].intersection(range(a,z));regions.append((v['name'],v['bank'],a,z,'fresh directed XOR only'))
# Individual address-preserving replacement qualification is not unconditional release or permission to relocate.
priority={'bound','reserve2','mask0','mask1'}
discard={'dummy1','tail3','aimpad'}
hold={'axeabi','getrow','cutservice','pairjump'}
rows=[];forbidden=[];spans=[[] for _ in range(4)]
for n,b,a,z,test in sorted(regions,key=lambda t:(t[1],t[2])):
 if n in priority:status='PRIORITY_CONDITIONAL';note='No functional read in established legal source domain; exact sentinel replay. Mask: code<=149; pointer-domain proofs. New consumer/addressing and integration require verification.'
 elif n in discard:status='DISCARD_CONDITIONAL';note={'dummy1':'Observed exact old-page reads from F085/F0AE (LDA abs,X, offset4); no blanket waiver; check live follow-up and open bus.','tail3':'Observed RTS at FF6D, offset2 reads FF6E; not no-read.','aimpad':'8 abstract branch-page dummy sites; index producer proof and full native coverage open.'}[n]
 elif n in hold:status='HOLD_ABI';note='Unreached by reset CFG, but diagnostic/external ABI must be inventoried before reclaim.'
 elif n in cfg['data_reference_candidates']:status='BOUND_CONDITIONAL';note='Conservative unconstrained index can reach; preserve current legal producers, validate full bound and bus before release.'
 else:status='LAYOUT_CONDITIONAL';note='No known functional access in reset CFG and compared tests. RTS, open bus, direct entry and placement checks remain required.'
 if status=='HOLD_ABI':forbidden.append((b,a,z,n))
 rows.append(dict(bank=b,start=f'{a:04X}',end_inclusive=f'{z-1:04X}',bytes=z-a,region=n,qualification=status,evidence=test,allowed='fixed-address data or code only after new consumer qualification; no relocation' if status!='HOLD_ABI' else 'preserve until ABI disposition',note=note))
 # Placement plan only: exclude ABI, discard and unconstrained bounds; reserve full pad3axe if top_neutral planned.
 if status in ('PRIORITY_CONDITIONAL','LAYOUT_CONDITIONAL') and n!='pad3axe':spans[b].append((a,z,n))
with (D/'resource_contract.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# Exact maximum page-aligned disjoint slots within contiguous eligible regions under the stated assumptions.
plan=[]
for b in range(4):
 r=[]
 for a,z,n in sorted(spans[b]):
  if r and r[-1][1]==a:r[-1]=(r[-1][0],z,r[-1][2]+[n])
  else:r.append((a,z,[n]))
 for a,z,n in r:
  pages=[x for x in range((a+255)&~255,z-255,256)];plan.append(dict(bank=b,start=f'{a:04X}',end=f'{z-1:04X}',bytes=z-a,regions=n,aligned_256_slots=[f'{p:04X}' for p in pages]))
# Exact finite bin-packing for illustrative demands: two page-aligned 256-byte tables in bank2, two 106-byte blocks bank0.
# Since addresses cannot be relocated and bank restriction is explicit, this verifies feasibility by exhaustive candidate placements.
items=[(2,256,256),(2,256,256),(0,106,1),(0,106,1)]
def solve(i,used):
 if i==len(items):return used
 b,size,align=items[i]
 for r in plan:
  if r['bank']!=b:continue
  a,z=int(r['start'],16),int(r['end'],16)+1
  for x in range((a+align-1)//align*align,z-size+1,align):
   if any(bb==b and x<zz and aa<x+size for bb,aa,zz in used):continue
   y=solve(i+1,used+[(b,x,x+size)])
   if y:return y
 return None
placement=solve(0,[]);assert placement
assert sum(r['bytes'] for r in rows)==1938
out={'nominal_tested_by_bank':dict(Counter({b:sum(r['bytes'] for r in rows if r['bank']==b) for b in range(4)})),'classification_bytes':dict(Counter({s:sum(r['bytes'] for r in rows if r['qualification']==s) for s in set(r['qualification'] for r in rows)})),'new_graphics_unconditional_bytes':0,'top_neutral_reserves_pad3axe_all_8_conservatively':True,'cool_neutral_extra_one_byte_not_in_total':'bank3 F3FB; local only; may be reused after placement proof','conditional_plan':plan,'example_placements':[{ 'bank':b,'start':f'{a:04X}','end':f'{z-1:04X}','bytes':z-a} for b,a,z in placement],'notes':'No combined ROM built. This is a fixed-address feasibility plan, not a proof of new consumers, instruction cycles, branch reach, page crossing or integration. Gateways FF70..FFFF are excluded. Existing sprite guards are excluded.'}
(D/'placement.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
