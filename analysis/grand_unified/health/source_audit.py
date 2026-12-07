import model as m,re,json,hashlib,csv,collections
from pathlib import Path
D=Path(__file__).parent; F=D/'gfx/source/fullgame'; O=D/'results'; R=m.ROM; S=m.S
# All included assembly sources, unused generated pair_data explicitly not cartridge allocation.
root=F/'prototype.asm'; sources=[]
for p in sorted([root,*F.glob('*.inc')]):
 s=p.read_text();refs=[x.name for x in [root,*F.glob('*.inc')] if re.search(r'include\s+"'+re.escape(p.name)+'"',x.read_text())];sources.append(dict(file=p.name,lines=len(s.splitlines()),sha=hashlib.sha256(p.read_bytes()).hexdigest(),included_by=refs,used_in_assembled_source=bool(refs) or p==root))
# All prefix pointers in frozen bank1 data; all valid length indices stay in PrefixData, even page-cross discarded address.
cat=json.load(open(F/'catalog.json'));bank=R[4096:8192];sym=S[1];lo=sym['PrefixLo']-0xf000;hi=sym['PrefixHi']-0xf000;pcnt=0;dummy=0;addr=[]
for i,p in enumerate(cat['paths']):
 ptr=bank[lo+i]+256*bank[hi+i];assert ptr==sym['PrefixData']+sum(len(v) for v in cat['paths'][:i]);
 for y in range(len(p)):
  a=ptr+y;assert not 0xf0e2<=a<0xf109;pcnt+=1;addr.append(a)
  if a>>8!=ptr>>8:
   dd=(ptr&0xff00)|(a&255);assert not 0xf0e2<=dd<0xf109;dummy+=1
# Listing-based explicit direct call sites for audio effect inspection (do not assume immediate always).
lines=(F/'build/bank3.lst').read_text().splitlines();sites=[]
for i,l in enumerate(lines):
 if re.search(r'\bjsr\s+PlaySfx\b',l):sites.append([v.strip() for v in lines[max(0,i-5):i+1]])
# Exact bank capacity accounting, each class conditional distinct.
with (O/'graphics_budget.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['bank','nominal_tail_before','new_local_candidate','tail_plus_new_nominal','additional_legacy_reserve_static_potential_excluded','note']);w.writerows([(0,84,212,296,0,'two alignment holes; index/pointer domain checked; native bus gate open'),(1,23,39,62,12,'GetRow; F4F4..F4FF candidate; F500..F53B dummy-read class excluded'),(2,129,512,641,419,'H5Bound tables; FA00..FBA2 existing reserve conservative; F3D1..F3FF, F896..F8FF,F996..F9FF excluded pending exact bus'),(3,2,4,6,0,'strict TIA timing open; edge probe consumes existing 16-byte pad')])
res=dict(sources=sources,prefix_effective_addresses=pcnt,prefix_dummy_addresses=dummy,prefix_range=[hex(min(addr)),hex(max(addr))],audio_call_site_count=len(sites),audio_call_sites=sites,notes='Generated but unused pair_data.inc is source-only; do not claim it as ROM savings. No formal CFG completeness from listing alone.')
(O/'source_audit.json').write_text(json.dumps(res,indent=2));print({k:v for k,v in res.items() if k not in ('sources','audio_call_sites')});print('\n'.join(' | '.join(x[-3:]) for x in sites))
