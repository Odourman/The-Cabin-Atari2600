"""Fail-closed adjudication of individually observed fourth-cycle branch dummy reads."""
import sys,gzip,json,collections
from pathlib import Path
def classify(s,rom):
 try:
  tag,now,begin,ordinal,bank,pc,addr,value,after=s.strip().split(',')
  now,begin,ordinal,bank,after=map(int,(now,begin,ordinal,bank,after));pc,addr,value=map(lambda x:int(x,16),(pc,addr,value))
  if tag!='C1_BUS_CYCLE' or bank!=after or ordinal!=4 or now-begin!=4:return None
  if not (0<=bank<=3 and pc>=0xf000 and addr>=0xf000 and addr<0xfff6):return None
  off=bank*4096+(pc&4095);op,offset=rom[off:off+2]
  if op not in (0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0):return None
  end=(pc+2)&65535;target=(end+offset-(256 if offset>=128 else 0))&65535
  if end>>8==target>>8 or addr!=((end&0xff00)|(target&255)):return None
  if value!=rom[bank*4096+(addr&4095)]:return None
  return (bank,pc,op,target,addr,ordinal,value)
 except (ValueError,IndexError):return None
e=Path(sys.argv[1]);rom=(e/'c1.bin').read_bytes();counts=collections.Counter();bad=[];n=0;first=None
for p in e.rglob('tia.log.gz'):
 with gzip.open(p,'rt') as f:
  for line in f:
   if line.startswith('C1_BUS_CYCLE,'):
    n+=1;r=classify(line,rom)
    if r is None:
     if len(bad)<100:bad.append([str(p),line.strip()])
    else:counts[r]+=1;first=first or line.strip()
negative={}
if first:
 for name,i,v in [('wrong_cycle',3,'3'),('wrong_bank',4,'1'),('hotspot_address',6,'fff6'),('wrong_value',7,'ff'),('wrong_instruction_start',2,'0')]:
  a=first.split(',');a[i]=v;negative[name]=classify(','.join(a),rom) is None;assert negative[name]
out={'observed_bus_cycles':n,'classified':sum(counts.values()),'unexplained':bad,'negative_controls':negative,'classes':[{'bank':k[0],'pc':k[1],'opcode':k[2],'target':k[3],'dummy':k[4],'instruction_cycle_ordinal':k[5],'value':k[6],'count':v} for k,v in counts.items()],'scope':'Exact observed branch instruction, bank, dummy address, ROM byte, and fourth bus cycle; no blanket read exemption. Original guard results remain unchanged.'};(e/'bus-audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
