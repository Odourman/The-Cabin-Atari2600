from pathlib import Path
import hashlib,re,json,collections,gzip
D=Path(__file__).parent
p=D/'base1/fullgame/build';q=D/'candidate/fullgame/build';a=(p/'TheCabin_NTSC_F6.bin').read_bytes();b=(q/'TheCabin_NTSC_F6.bin').read_bytes();assert len(a)==len(b)==16384
assert hashlib.sha256(a).hexdigest()=='e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8';assert hashlib.sha256(b).hexdigest()=='3b1e73ce2704b161fb31c471b32afac94b8368fcdf5452a852dbcb320b31a033';diff=[(i,x,y) for i,(x,y) in enumerate(zip(a,b)) if x!=y];assert len(diff)==97 and all(0x1027<=i<0x10d8 for i,_,_ in diff)
def sym(p):return {x:int(y,16) for x,y in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',p.read_text(),re.M)}
symbols=[];unchanged=0
for k in range(4):
 sa,sb=sym(p/f'bank{k}.sym'),sym(q/f'bank{k}.sym');unchanged+=sum(sa[x]==sb[x] for x in sa.keys()&sb.keys());
 for x in sorted(sa.keys()|sb.keys()):
  old,new=sa.get(x),sb.get(x)
  if old!=new:
   assert k==1 and all(v is None or 0xf027<=v<0xf0d8 for v in (old,new)),(k,x,old,new)
   symbols.append({'bank':k,'symbol':x,'old':old,'new':new})
branch=[];absolute=[];ins={};S=sym(q/'bank1.sym')
for l in (q/'bank1.lst').read_text().splitlines():
 m=re.match(r'^\s*\d+\s+([a-f0-9]{4})\s+((?:[a-f0-9]{2} ){0,2}[a-f0-9]{2})\s+([a-z]{3})\s*(.*?)\s*$',l)
 if not m:continue
 pc=int(m[1],16)
 if not 0xf027<=pc<0xf0c5:continue
 bb=bytes.fromhex(m[2]);op=m[3];arg=m[4];assert b[0x1000+pc-0xf000:0x1000+pc-0xf000+len(bb)]==bb
 ins[pc]=dict(pc=pc,bytes=bb.hex(),op=op,arg=arg)
 if bb[0] in (0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0):
  off=int.from_bytes(bb[1:],'little',signed=True);target=pc+2+off;assert target==S[arg];branch.append(dict(pc=pc,target=target,page_cross=(pc+2)>>8!=target>>8,op=op))
 if len(bb)==3:
  target=int.from_bytes(bb[1:],'little');label=arg.split(',')[0];assert target==S[label];absolute.append(dict(pc=pc,target=target,op=op,arg=arg))
assert sum(len(bytes.fromhex(r['bytes'])) for r in ins.values())==158
assert all(r['target'] in ins and not r['page_cross'] for r in branch)
assert all(r['target'] in ins or r['target'] in (S['ToGameReturn'],S['FullRows'],S['SpanLo'],S['SpanHi']) for r in absolute)
# No live external callsite targets internal addresses. ToRect wrapper and all three callsites unchanged.
for bank in (0,1,2,3):
 for l in (p/f'bank{bank}.lst').read_text().splitlines():
  m=re.match(r'^\s*\d+\s+([a-f0-9]{4})\s+(20|4c) ([a-f0-9]{2}) ([a-f0-9]{2})\s+([a-z]{3})\s+(\w+)',l)
  if m and m[6] in ('RectService','ToRect'):
   pc=int(m[1],16);off=bank*4096+pc-0xf000;assert a[off:off+3]==b[off:off+3]
# Entire outside-byte and stable symbol ledger
out=dict(changed=len(diff),unchanged=16384-len(diff),unchanged_symbols=unchanged,symbol_deltas=symbols,instructions=list(ins.values()),branches=branch,absolute_operands=absolute,branch_crossings=sum(x['page_cross'] for x in branch),reserved_padding=0xf0d8-0xf0c5)
(D/'audit-result.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k not in ('instructions','branches','absolute_operands')});print('instructions',len(ins),'branches',len(branch),'absolute',len(absolute))
