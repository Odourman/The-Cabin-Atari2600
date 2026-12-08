import re,json
from pathlib import Path
D=Path(__file__).parent;cfg=json.loads((D/'static_cfg.json').read_text());reach=[set(int(x,16) for x in q) for q in cfg['reachable_addresses']];old=json.loads((D/'resume_variants.json').read_text());out={}
for v in old:
 if v['name'] in ('edge_early','cool_fast','cool_neutral'):continue
 b=v['bank'];a,z=v['fragments'][0];hits=[];refs=[]
 for l in (D/f'reference/fullgame/build/bank{b}.lst').read_text().splitlines():
  q=re.match(r'^\s*\d+\s+(f[0-9a-f]{3})\s+((?:[0-9a-f]{2}\s+){1,3})([a-z]{3})\s*(.*?)\s*$',l)
  if not q:continue
  pc=int(q[1],16);bb=bytes.fromhex(q[2]);op=q[3];arg=q[4].split(';')[0].strip()
  if pc not in reach[b]:continue
  if any(a<=i<z for i in range(pc,pc+len(bb))):hits.append([hex(pc),op,arg])
  if len(bb)==3 and op not in ('jmp','jsr'):
   t=int.from_bytes(bb[1:],'little');indexed=arg.endswith((',x',',y'))
   if max(a,t)<min(z,t+(256 if indexed else 1)):refs.append([hex(pc),op,arg,'possible_index' if indexed else 'direct'])
 out[v['name']]={'opcode_operand_hits':hits,'possible_data_refs':refs,'range':[a,z]};assert not hits,(v['name'],hits)
(D/'old_region_static.json').write_text(json.dumps(out,indent=2));print({k:len(v['possible_data_refs']) for k,v in out.items()})
