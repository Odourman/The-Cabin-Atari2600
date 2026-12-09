from pathlib import Path
import re,hashlib,collections,json,csv,sys
D=Path(__file__).resolve().parent;B=D/sys.argv[1]/'build';R=(B/'TheCabin_NTSC_F6.bin').read_bytes()
ops=set('lda sta ldx ldy stx sty adc sbc cmp cpx cpy and ora eor bit inc dec asl lsr rol ror inx iny dex dey tax tay txa tya tsx txs pha pla php plp clc sec cld sei bcc bcs beq bne bmi bpl bvs bvc jmp jsr rts nop'.split());branches=set('bcc bcs beq bne bmi bpl bvs bvc'.split());I=[];S=[]
for b in range(4):
 ii={}
 for l in (B/f'bank{b}.lst').read_text().splitlines():
  q=re.match(r'^\s*\d+\s+(f[0-9a-f]{3})\s+((?:[0-9a-f]{2}\s+){1,3})([a-z]{3})\s*(.*?)\s*$',l)
  if q and q[3] in ops:
   a=int(q[1],16);bb=bytes.fromhex(q[2]);assert R[b*4096+a-0xf000:b*4096+a-0xf000+len(bb)]==bb
   ii[a]=(bb,q[3],q[4].split(';')[0].strip())
 I.append(ii);S.append({k:int(v,16) for k,v in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',(B/f'bank{b}.sym').read_text(),re.M)})
regions=[dict(bank=b,start=a,end=e,region=n) for b,a,e,n in [(0,0xfb96,0xfc00,'B0_FB96'),(0,0xfc96,0xfd00,'B0_FC96'),(2,0xf600,0xf800,'B2_F600'),(2,0xfa00,0xfba3,'B2_FA00')]];regionby={(v['bank'],a):v['region'] for v in regions for a in range(v['start'],v['end'])}
# Conservative control flow tracking all branch alternatives and return addresses. Immediate load->branch
# predicates only when proved by the immediately preceding instruction, not a heuristic branch whitelist.
# state flags C,Z,N,V each -1=unknown. Keep exact flags when instruction semantically preserves them.
def advance_flags(bb,op,arg,fl):
 c,z,n,v=fl;imm=arg.startswith('#') and len(bb)==2
 if op in ('clc','sec'):c=int(op=='sec')
 elif op in ('lda','ldx','ldy'):
  if imm:z=int(bb[1]==0);n=bb[1]>>7
  else:z=n=-1
 elif op in ('pla','inx','iny','dex','dey','tax','tay','txa','tya','tsx','inc','dec','and','ora','eor'):z=n=-1
 elif op in ('cmp','cpx','cpy','asl','lsr','rol','ror'):c=z=n=-1
 elif op in ('adc','sbc','plp'):c=z=n=v=-1
 elif op=='bit':z=n=v=-1
 return c,z,n,v
# JSR return address is PC+2, RTS final dummy reads that address then next PC.
Q=collections.deque((b,0xff90,(),(-1,)*4) for b in range(4));seen=set();reachable=[set() for _ in range(4)];unknown=[];depths=collections.Counter();edges=collections.Counter();targets=collections.Counter();dummy=collections.defaultdict(list);count=0
while Q:
 b,a,st,fl=Q.popleft();key=(b,a,st,fl)
 if key in seen:continue
 seen.add(key)
 if a not in I[b]:
  unknown.append((b,hex(a),[hex(x) for x in st],fl));continue
 bb,op,arg=I[b][a];reachable[b].add(a);depths[len(st)]+=1;nf=advance_flags(bb,op,arg,fl);n=a+len(bb);nb=b
 # F6 switch only by a real unindexed LDA $FFF6..9 on current source. PC continues in new bank.
 if op=='lda' and len(bb)==3 and bb[0]==0xad and 0xfff6<=int.from_bytes(bb[1:],'little')<=0xfff9:nb=int.from_bytes(bb[1:],'little')-0xfff6
 for k in range(len(bb)):
  q=regionby.get((b,a+k));
  if q:targets[(q,'opcode/operand')]+=1
 if op in branches:
  off=int.from_bytes(bb[1:],'little',signed=True);t=n+off
  idx={'bcc':0,'bcs':0,'beq':1,'bne':1,'bmi':2,'bpl':2,'bvs':3,'bvc':3}[op];want=int(op in ('bcs','beq','bmi','bvs'));known=fl[idx]
  if known!=want:
   ff=list(nf);ff[idx]=1-want;Q.append((b,n,st,tuple(ff)));edges['branch_not_taken']+=1
  if known!=1-want:
   ff=list(nf);ff[idx]=want;Q.append((b,t,st,tuple(ff)));edges['branch_taken']+=1
   ad=n;reg=regionby.get((b,ad))
   if reg:dummy[reg].append((b,a,ad,'branch_next'))
   if n>>8!=t>>8:
    ad=(n&0xff00)|(t&255);reg=regionby.get((b,ad))
    if reg:dummy[reg].append((b,a,ad,'branch_page_dummy'))
 elif op=='jmp':Q.append((nb,int.from_bytes(bb[1:],'little'),st,nf));edges['jmp']+=1
 elif op=='jsr':
  if len(st)>=6:unknown.append((b,hex(a),'depth>6',fl));continue
  Q.append((b,int.from_bytes(bb[1:],'little'),st+(a+2,),nf));edges['jsr']+=1
 elif op=='rts':
  if not st:unknown.append((b,hex(a),'empty return stack',fl));continue
  ra=st[-1];reg=regionby.get((b,ra))
  if reg:dummy[reg].append((b,a,ra,'rts_final'))
  Q.append((b,ra+1,st[:-1],nf));edges['rts']+=1
 else:
  # NMOS implied/accumulator instructions and push/pop fetch next byte as discard.
  if len(bb)==1:
   reg=regionby.get((b,n))
   if reg:dummy[reg].append((b,a,n,'implied_next'))
  Q.append((nb,n,st,nf));edges['next']+=1
 if len(seen)>1500000:raise RuntimeError('state explosion')
# All absolute and indirect reference sites in reachable listing, conservative index ranges (except proven source contracts).
# List address ranges with unconstrained 8-bit indexes; later explicitly discharge producer bounds.
refs=collections.defaultdict(list);ind=[]
for b,pcset in enumerate(reachable):
 for a in sorted(pcset):
  bb,op,arg=I[b][a]
  if arg.startswith('('):ind.append((b,a,op,arg));continue
  if len(bb)==3 and op not in ('jmp','jsr'):
   base=int.from_bytes(bb[1:],'little');ix=arg.endswith((',x',',y'))
   for v in regions:
    if v['bank']!=b:continue
    lo,hi=v['start'],v['end'];eff=sorted(set(range(base,base+(256 if ix else 1)))&set(range(lo,hi)))
    dum=sorted({(base&0xff00)|((base+i)&255) for i in range(256) if base%256+i>=256}&set(range(lo,hi))) if ix else []
    if eff or dum:refs[v['region']].append({'pc':f'{a:04X}','op':op,'arg':arg,'effective':f'{min(eff):04X}..{max(eff):04X}' if eff else '', 'dummy':f'{min(dum):04X}..{max(dum):04X}' if dum else ''})
res={'states':len(seen),'reachable_pc_counts':list(map(len,reachable)),'listing_counts':list(map(len,I)),'unknown_count':len(unknown),'unknown':unknown[:200],'max_call_depth':max(depths),'edges':dict(edges),'opcode_region_hits':[{ 'region':k[0],'type':k[1],'count':v} for k,v in targets.items()],'dummy_region_hits':{k:sorted(set(v)) for k,v in dummy.items()},'data_reference_candidates':dict(refs),'indirect':ind,'reachable_addresses':[[f'{a:04X}' for a in sorted(q)] for q in reachable]}
(D/(sys.argv[1]+'-static_cfg.json')).write_text(json.dumps(res,indent=2));print({k:v for k,v in res.items() if k not in ('reachable_addresses','data_reference_candidates','unknown','indirect')});print('unknown',unknown[:20]);print('indirect',ind);print('refs', {k:len(v) for k,v in refs.items()})
