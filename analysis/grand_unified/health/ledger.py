from pathlib import Path
import model as m,re,json,csv,collections,itertools
D=Path(__file__).parent; F=D/'gfx/source/fullgame'; O=D/'results'; R=m.ROM; S=m.S
ops=set('lda sta ldx ldy stx sty adc sbc cmp cpx cpy and ora eor bit inc dec asl lsr rol ror inx iny dex dey tax tay txa tya tsx txs pha pla php plp clc sec cld sei bcc bcs beq bne bmi bpl bvs bvc jmp jsr rts nop'.split())
I=[]
for b in range(4):
 ii={}
 for l in (F/f'build/bank{b}.lst').read_text().splitlines():
  q=re.match(r'^\s*\d+\s+(f[0-9a-f]{3})\s+((?:[0-9a-f]{2}\s+){1,3})([a-z]{3})\s*(.*?)\s*$',l)
  if q and q[3] in ops:
   a=int(q[1],16);bb=bytes.fromhex(q[2]);assert R[b*4096+a-0xf000:b*4096+a-0xf000+len(bb)]==bb
   ii[a]=(bb,q[3],q[4].split(';')[0].strip())
 I.append(ii)
# All emitted code rows + data ranges, plus gateway holes (excluded from budget).
ends=[0xff1c,0xff59,0xfeef,0xff6e]; regions=[(1,0xf0e2,0xf109,'GetRow candidate dead'),(2,0xf600,0xf800,'H5Bound unused'),(3,0xf3f8,0xf3fc,'Cool reclaimed after isolated patch'),(2,0xf3d1,0xf400,'align padding'),(2,0xf896,0xf900,'H5SpanLo pad'),(2,0xf996,0xfba3,'H5SpanHi pad/reserve'),(1,0xf4f4,0xf53c,'RR1 remainder; known dummy page reads'),(0,0xf0f3,0xf0fe,'render alignment pad'),(1,0xf0c9,0xf0d8,'Rect padding'),(3,0xf06f,0xf07e,'Game padding'),(3,0xf564,0xf574,'Select padding'),(3,0xf5dc,0xf5e4,'ShowAxe padding'),(3,0xf733,0xf734,'game pad'),(3,0xff4d,0xff52,'RC2 pad')]
for b,e in enumerate(ends):regions.append((b,e,0xff70,'tail before gateway'))
# Consider arbitrary 8-bit index, even illegal data states; explicit separate dummy read intervals.
# All absolute accesses from listings, control flow and potential data addresses, excluding switch stubs (crossbank switch explicit).
def hits(b,lo,hi):
 out=[]
 for a,(bb,op,arg) in I[b].items():
  if len(bb)==3 and not arg.startswith('#'):
   base=bb[1]+256*bb[2];idx=arg.endswith((',x',',y'));eff=set(range(base,base+(256 if idx else 1)));dummy={(base&0xff00)|((base+i)&255) for i in range(256) if (base&255)+i>=256} if idx else set(); e=sorted(eff&set(range(lo,hi)));d=sorted(dummy&set(range(lo,hi)))
   if e or d:out.append(dict(pc=f'{a:04X}',op=op,arg=arg,effective=[f'{min(e):04X}',f'{max(e):04X}'] if e else [],dummy=[f'{min(d):04X}',f'{max(d):04X}'] if d else []))
  if op in {'bcc','bcs','beq','bne','bmi','bpl','bvs','bvc'}:
   t=a+2+int.from_bytes(bb[1:],'little',signed=True)
   if lo<=t<hi:out.append(dict(pc=f'{a:04X}',op=op,arg=arg,branch=f'{t:04X}'))
 return out
out=[]
for b,l,h,n in regions:
 x=hits(b,l,h);inside=[a for a in I[b] if l<=a<h];outside=[a for a in x if not l<=int(a['pc'],16)<h];out.append(dict(bank=b,start=f'{l:04X}',end_exclusive=f'{h:04X}',size=h-l,reason=n,internal_instructions=len(inside),external_absolute_or_branch=outside))
(O/'region_audit.json').write_text(json.dumps(out,indent=2))
# Exact byte map: every ROM byte covered; unknown data/pad remains explicitly nonallocatable.
with (O/'rom_map.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['bank','address','byte','class','instruction','symbol','candidate_region'])
 for b in range(4):
  code={a+i:f'{a:04X} {op} {arg}' for a,(bb,op,arg) in I[b].items() for i in range(len(bb))};labels=collections.defaultdict(list)
  for n,a in S[b].items():
   if a>=0xf000:labels[a].append(n)
  for a in range(0xf000,0x10000):
   region='; '.join(n for bank,l,h,n in regions if bank==b and l<=a<h);cl='instruction' if a in code else 'gateway/vectors/reserved' if a>=0xff70 else 'tail' if a>=ends[b] else 'data/pad (not proven free)';w.writerow([b,f'{a:04X}',f'{R[b*4096+a-0xf000]:02X}',cl,code.get(a,''),';'.join(labels[a]),region])
# All 128 RAM bytes mapped, operand references with symbolic aliases and phase/PC; indexed ranges are conservative for static references.
ramrefs=collections.defaultdict(list)
for b,ii in enumerate(I):
 for a,(bb,op,arg) in ii.items():
  if len(bb)!=2 or arg.startswith('#') or op in {'bcc','bcs','beq','bne','bmi','bpl','bvs','bvc'}:continue
  z=bb[1];inds=arg.endswith((',x',',y'));indirect=arg.startswith('(')
  if indirect:addr=[z,(z+1)&255]
  elif inds:
   # do not invent variable length; list operand base and mark indexed.
   addr=[z]
  else:addr=[z]
  for q in addr:
   if 128<=q<=255:ramrefs[q].append(f'{b}:{a:04X} {op} {arg}'+(' [indexed base only]' if inds else ''))
obs=json.loads((O/'ram_access_observed.json').read_text());aliases=collections.defaultdict(list)
for n,a in S[3].items():
 if 128<=a<=255:aliases[a].append(n)
with (O/'ram_map.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['address','aliases','allocation','observed_model_R_W_phase_approx','static_operand_base_refs','safe_new_allocation'])
 for a in range(128,256):w.writerow([f'{a:02X}',';'.join(aliases[a]),'stack reserve' if a>=245 else 'records/run mode' if a>=240 else 'round/persistent or phase overlay',json.dumps(obs.get(f'{a:02X}',{})),';'.join(ramrefs[a]),'NO; no global liveness proof'])
print('instruction rows',[len(x) for x in I]);print('tails',[0xff70-e for e in ends]);print('region audit')
for q in out:print(q['bank'],q['start'],q['end_exclusive'],q['size'],q['reason'],len(q['external_absolute_or_branch']),q['external_absolute_or_branch'][:4])
# Dynamic scheduling exhaustive graph. Actual GFX1 table extracted from assembled bytes.
t=S[3]['GfxTable'];table=R[3*4096+t-0xf000:3*4096+t-0xf000+32]
for mask in range(8):
 for p in range(3):
  want=next(((p+i)%3 for i in (1,2,3) if mask>>(p+i)%3&1),3);assert table[mask*4+p]==want
# empty axe fallback: when mask has axe but zero physical mask, only live monsters eligible in swing state.
def step(prev,mask,empty):
 k=table[mask*4+prev];valid=mask&~(4 if empty else 0)
 if k==2 and empty:
  k=0 if mask&1 else 1 if mask&2 else 3
 p=k if k!=3 else (2 if mask&4 and empty else prev)
 return p,k,valid
front={(p,0,0,0) for p in range(3)};seen=set(front);edges=0;worst=[0]*3
while front:
 nxt=set()
 for p,*ages in front:
  for mask,empty in itertools.product(range(8),range(2)):
   if empty and not mask&4:continue
   q,k,valid=step(p,mask,empty);na=tuple((ages[i]+1 if valid>>i&1 and i!=k else 0) for i in range(3));edges+=1
   worst=[max(x,y) for x,y in zip(worst,na)];assert max(na)<=2,(p,mask,empty,k,ages,na)
   v=(q,*na)
   if v not in seen:nxt.add(v)
 seen|=nxt;front=nxt
res=dict(table=list(table),states=len(seen),edges=edges,max_missed=worst,constant_dual_blank=[step(p,7,True) for p in range(3)])
(O/'scheduler_graph.json').write_text(json.dumps(res,indent=2));print('scheduler',res)
