import json,collections,itertools
from pathlib import Path
D=Path(__file__).parent
c=json.loads((D/'cp1/restore/fullgame/catalog.json').read_text());paths=c['paths']; spans=[tuple(x) for x in c['spans']];codes={s:i for i,s in enumerate(spans)}
# Independent prefix set oracle, actual native four masks read from frozen bank0
rom=(D/'h1/build/TheCabin_NTSC_F6.bin').read_bytes()[:4096]; full=rom[0xa00:0xb00]; mt=[rom[i:i+150] for i in [0xb00,0xc00,0xd00,0xd96]]
# Determine mask addresses from actual symbol file, not assumed table placement.
syms={l.split()[0]:int(l.split()[1],16) for l in (D/'h1/build/bank0.sym').read_text().splitlines() if len(l.split())>=2 and all(ch in '0123456789abcdefABCDEF' for ch in l.split()[1])};mt=[rom[syms['Mask'+str(i)]-0xf000:syms['Mask'+str(i)]-0xf000+150] for i in range(4)]
def cells(code):
 return set(range(spans[code][0],spans[code][1]+1)) if code else set()
def state(i,L):
 p=paths[i][:L];lim=p[-1][1] if p else (0 if i<8 else 12);partial=codes[min(a for a,b in p if b==lim),max(a for a,b in p if b==lim)] if p else 0
 return i*16,lim+i*16,partial

def rowcode(i,L,y):
 base,lim,partial=state(i,L);idx=base+y
 return partial if idx==lim else full[idx] if (idx<lim if i<8 else idx>lim) else 0

def decode(v):
 # 40 PF cells; left PF1/PF2 and right PF0/PF1. Walls not included.
 a,b,c,d=v; bits=[0]*4+[bool(a&(128>>i)) for i in range(8)]+[bool(b&(1<<i)) for i in range(8)]+[bool(c&(16<<i)) for i in range(4)]+[bool(d&(128>>i)) for i in range(8)]+[0]*8
 return {i-7 for i,b in enumerate(bits) if b}
pr={};rows={};co=collections.Counter();
for i,p in enumerate(paths):
 for L in range(len(p)+1):
  pr[i,L]=set(map(tuple,p[:L])); rr=[]
  for y in range(13):
   code=rowcode(i,L,y);v=tuple(m[code] for m in mt);actual={x for x,b in pr[i,L] if b==y};assert cells(code)==actual and decode(v)==actual,(i,L,y,code,v,actual,decode(v));rr.append(v)
  rows[i,L]=rr
# Evaluate every allowed pair and all 13 rows, including native mask union and selective consumer.
coverage=collections.Counter(); w=[]; maxL=0;bad=0; paircnt=0;maxjoint=[]
for u,d in itertools.product(range(8),range(8,16)):
 for l,kmax in enumerate(c['thresholds'][u*8+d-8]):
  for k in range(kmax+1):
   paircnt+=1;both=pr[u,l]|pr[d,k];assert not(pr[u,l]&pr[d,k]);maxL=max(maxL,l+k)
   if l+k==62:maxjoint.append([u,d,l,k])
   for y in range(13):
    v=tuple(a|b for a,b in zip(rows[u,l][y],rows[d,k][y]));oracle={x for x,b in both if b==y};assert decode(v)==oracle
    if 2<=y<=10:
     coverage['middle_cells']+=len(oracle)
     for key,last in [('L',12),('LR0',16),('E0',19),('F0',20),('F8',21),('FC',22),('FE',23)]:
      coverage[key]+=sum(x<=last for x in oracle)
     assert decode((v[0],v[1],v[2],v[3]&0xf0))=={x for x in oracle if x<=20}
   # witness for combined fixture: all max per path pair plus selected extremes
   if l==0 or k==0 or l+k==62: w.append([u,d,l,k])
res={'paths':len(paths),'prefixes':len(pr),'native_table_prefix_row_checks':len(pr)*13,'pairs':paircnt,'pair_row_checks':paircnt*13,'nonoverlap':True,'maxjoint':maxL,'maxjoint_witness_count':len(maxjoint),'maxjoint_witnesses':maxjoint,'middle_cell_weighted_coverage':dict(coverage),'coverage_percent':{k:round(v/coverage['middle_cells']*100,5) for k,v in coverage.items() if k!='middle_cells'},'scope':'catalog threshold permitted, not natural reachability; unweighted per pair, cells across central 9 logical rows; not physical pixel/occlusion gain'}
assert paircnt==52564 and maxL==62
(D/'catalog_audit.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
