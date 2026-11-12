#!/usr/bin/env python3
"""T2E: standalone 6502 opcode-cycle *model*, not DASM/Stella/py65/ROM.

Tests a concrete, intentionally unoptimized bitmap-only root-to-tip traversal
routine for T1B's PROVISIONAL grid, against an independent Python reference.
Uses genuine NMOS 6502 opcodes and tabulated cycle counts for the implemented
subset, including branch-taken/page-crossing penalties. Not independently CPU-verified.
No source/game ROM is changed.
"""
import collections
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
BASE=ROOT/'input_T2D_bitmap_only_probe.py'
spec=importlib.util.spec_from_file_location('t2d_source', BASE)
t2d=importlib.util.module_from_spec(spec);spec.loader.exec_module(t2d)

ORG=0xF000
NEIGH=(0xF100,0xF200,0xF300,0xF400)
BYTE_TABLE=0xF500
MASK_TABLE=0xF600
ZP_CUR=0x80
ZP_PREV=0x81
ZP_NEXT=0x82
ZP_TARGET=0x83
ZP_CUTTING=0x84
ZP_BM=0x90

OPCODES={
 'LDA_imm':(0xA9,2,2),'LDA_zp':(0xA5,2,3),'LDA_absY':(0xB9,3,4),
 'LDA_zpX':(0xB5,2,4),'LDY_zp':(0xA4,2,3),'STA_zp':(0x85,2,3),
 'STA_zpX':(0x95,2,4),'STY_zp':(0x84,2,3),'CMP_imm':(0xC9,2,2),
 'CMP_zp':(0xC5,2,3),'BEQ_rel':(0xF0,2,2),'BNE_rel':(0xD0,2,2),
 'JMP_abs':(0x4C,3,3),'TAY':(0xA8,1,2),'TAX':(0xAA,1,2),
 'AND_absY':(0x39,3,4),'AND_zpX':(0x35,2,4),
 'EOR_imm':(0x49,2,2),'BRK':(0x00,1,7),
}

class Assembler:
 def __init__(self):self.lines=[];self.labels={}
 def label(self, label):self.lines.append(('label',label))
 def add(self,opcode,operand=None):
  assert opcode in OPCODES;self.lines.append((opcode,operand))
 def assemble(self):
  pc=ORG
  for op,val in self.lines:
   if op=='label':assert val not in self.labels;self.labels[val]=pc
   else:pc+=OPCODES[op][1]
  assert pc<0xF100,hex(pc)  # ensures no overlap with tables
  code=bytearray();listing=[];pc=ORG
  for op,val in self.lines:
   if op=='label':listing.append('%04X <%s>:'%(pc,val));continue
   opcode,length,_=OPCODES[op];bytes_=[opcode]
   if length==2:
    if op.endswith('_rel'):
     destination=self.labels[val];offset=destination-(pc+2)
     assert -128<=offset<=127,(op,val,offset)
     bytes_.append(offset&255)
    else:bytes_.append(val&255)
   elif length==3:
    x=self.labels[val] if isinstance(val,str) else val
    bytes_.extend((x&255,(x>>8)&255))
   code.extend(bytes_)
   listing.append('%04X  %-9s %s'%(pc,' '.join('%02X'%b for b in bytes_),op+' '+(val if isinstance(val,str) else (hex(val) if val is not None else ''))))
   pc+=length
  return bytes(code),'\n'.join(listing)+'\n'

def codegen():
 a=Assembler()
 a.add('LDA_imm',0xFF);a.add('STA_zp',ZP_PREV)
 a.add('LDA_imm',0);a.add('STA_zp',ZP_CUTTING)
 a.label('walk');a.add('LDA_imm',255);a.add('STA_zp',ZP_NEXT)
 for i in range(4):
  s='neighbor_%d_done'%i
  a.add('LDY_zp',ZP_CUR)
  a.add('LDA_absY',NEIGH[i]);a.add('CMP_imm',255);a.add('BEQ_rel',s)
  a.add('CMP_zp',ZP_PREV);a.add('BEQ_rel',s)
  a.add('TAY');a.add('LDA_absY',BYTE_TABLE);a.add('TAX')
  a.add('LDA_zpX',ZP_BM);a.add('AND_absY',MASK_TABLE);a.add('BEQ_rel',s)
  a.add('STY_zp',ZP_NEXT)
  a.label(s)
 a.add('LDA_zp',ZP_CUR);a.add('CMP_zp',ZP_TARGET);a.add('BNE_rel','after_match')
 a.add('LDA_imm',1);a.add('STA_zp',ZP_CUTTING)
 a.label('after_match');a.add('LDA_zp',ZP_CUTTING);a.add('BEQ_rel','after_clear')
 a.add('LDY_zp',ZP_CUR);a.add('LDA_absY',BYTE_TABLE);a.add('TAX')
 a.add('LDA_absY',MASK_TABLE);a.add('EOR_imm',255)
 a.add('AND_zpX',ZP_BM);a.add('STA_zpX',ZP_BM)
 a.label('after_clear');a.add('LDA_zp',ZP_CUR);a.add('STA_zp',ZP_PREV)
 a.add('LDA_zp',ZP_NEXT);a.add('CMP_imm',255);a.add('BEQ_rel','end')
 a.add('STA_zp',ZP_CUR);a.add('JMP_abs','walk')
 a.label('end');a.add('BRK')
 return a.assemble()

class CpuSubset:
 """Minimal subset interpreter for exactly the emitted opcodes and flags.
     Models published 6502 opcode timings; not a substitute for py65/Stella."""
 def __init__(self,ram):self.mem=ram;self.pc=ORG;self.a=self.x=self.y=0;self.z=False;self.cycles=0;self.instructions=0;self.branch_crosses=0;self.branch_taken=0;self.abs_y_crosses=0;self.opcounts=collections.Counter()
 def nz(self,v):self.z=(v&255)==0
 def fetch(self):n=self.mem[self.pc];self.pc=(self.pc+1)&0xFFFF;return n
 def run(self,limit=120_000):
  while self.instructions<limit:
   pc0=self.pc;op=self.fetch();self.instructions+=1;self.opcounts['%02X'%op]+=1
   if op==0x00:
    self.cycles+=7
    estimated=sum(OPCODES[name][2]*count for name,(opcode,_,_) in OPCODES.items() for key,count in self.opcounts.items() if int(key,16)==opcode)
    assert self.cycles==estimated+self.branch_taken+self.branch_crosses+self.abs_y_crosses, (self.cycles,estimated,self.branch_taken,self.branch_crosses,self.abs_y_crosses)
    return
   if op==0xA9:self.a=self.fetch();self.nz(self.a);self.cycles+=2
   elif op==0xA5:self.a=self.mem[self.fetch()];self.nz(self.a);self.cycles+=3
   elif op==0xB9:
    lo=self.fetch();hi=self.fetch();base=lo+(hi<<8);addr=(base+self.y)&0xFFFF
    self.a=self.mem[addr];self.nz(self.a)
    cross=(base>>8)!=(addr>>8);self.abs_y_crosses+=int(cross);self.cycles+=4+cross
   elif op==0xB5:self.a=self.mem[(self.fetch()+self.x)&255];self.nz(self.a);self.cycles+=4
   elif op==0xA4:self.y=self.mem[self.fetch()];self.nz(self.y);self.cycles+=3
   elif op==0x85:self.mem[self.fetch()]=self.a;self.cycles+=3
   elif op==0x95:self.mem[(self.fetch()+self.x)&255]=self.a;self.cycles+=4
   elif op==0x84:self.mem[self.fetch()]=self.y;self.cycles+=3
   elif op==0xC9:self.z=self.a==self.fetch();self.cycles+=2
   elif op==0xC5:self.z=self.a==self.mem[self.fetch()];self.cycles+=3
   elif op in (0xF0,0xD0):
    disp=self.fetch();taken=self.z if op==0xF0 else not self.z
    self.cycles+=2
    if taken:
     self.branch_taken+=1
     old=self.pc;self.pc=(self.pc+(disp if disp<128 else disp-256))&0xFFFF
     cross=(old>>8)!=(self.pc>>8);self.branch_crosses+=int(cross);self.cycles+=1+cross
   elif op==0x4C:
    lo=self.fetch();hi=self.fetch();self.pc=lo+(hi<<8);self.cycles+=3
   elif op==0xA8:self.y=self.a;self.nz(self.y);self.cycles+=2
   elif op==0xAA:self.x=self.a;self.nz(self.x);self.cycles+=2
   elif op==0x39:
    lo=self.fetch();hi=self.fetch();base=lo+(hi<<8);addr=(base+self.y)&0xFFFF
    self.a&=self.mem[addr];self.nz(self.a)
    cross=(base>>8)!=(addr>>8);self.abs_y_crosses+=int(cross);self.cycles+=4+cross
   elif op==0x35:self.a&=self.mem[(self.fetch()+self.x)&255];self.nz(self.a);self.cycles+=4
   elif op==0x49:self.a^=self.fetch();self.nz(self.a);self.cycles+=2
   else:raise AssertionError('unexpected opcode %02X at %04X'%(op,pc0))
  raise AssertionError('instruction limit exceeded at %04X'%self.pc)


def load_machine(g,paths,target,root_index,code):
 assert len(g.eligible)<255, 'Single-byte cell indices require fewer than 255 index values'
 m=bytearray(65536)
 m[ORG:ORG+len(code)]=code
 for ix,p in enumerate(g.eligible):
  m[BYTE_TABLE+ix]=ix>>3;m[MASK_TABLE+ix]=1<<(7-(ix&7))
  for d,(dx,dy) in enumerate(t2d.D):
   m[NEIGH[d]+ix]=g.index.get((p[0]+dx,p[1]+dy),255)
 bitmap=t2d.OneBitmap(g);bitmap.encode(paths)
 m[ZP_BM:ZP_BM+g.bytelen]=bitmap.bits
 m[ZP_CUR]=g.index[g.roots[root_index]]
 m[ZP_TARGET]=g.index[target]
 return m,bitmap

def reference(g,paths,cell):
 cp=[p[:] for p in paths]
 for v in range(2):
  if cell in cp[v]:
   cp[v]=cp[v][:cp[v].index(cell)];return cp,v
 raise AssertionError('target not occupied')

def test_case(g,paths,target,code):
 expected,owner=reference(g,paths,target)
 mem,_=load_machine(g,paths,target,owner,code)
 cpu=CpuSubset(mem);cpu.run()
 after=t2d.OneBitmap(g);after.bits=bytearray(cpu.mem[ZP_BM:ZP_BM+g.bytelen]);decoded,_=after.reconstruct()
 assert decoded==expected,(g.kind,'corrupt',target,owner,decoded,expected)
 return {'owner':owner,'target':list(target),'victim_len':len(paths[owner]),'removed':len(paths[owner])-len(expected[owner]),'cycles':cpu.cycles,'instructions':cpu.instructions,'branch_page_crosses':cpu.branch_crosses,'table_page_crosses':cpu.abs_y_crosses}

def main():
 code,listing=codegen();(ROOT/'EXAMPLE_6502_OPCODES.lst').write_text(listing)
 (ROOT/'EXAMPLE_6502_OPCODES.sha256').write_text(hashlib.sha256(code).hexdigest()+'\n')
 out={'type':'instruction-interpreter-model-not-real_dasm_or_stella','code_sha256':hashlib.sha256(code).hexdigest(),'code_bytes':len(code),'origin':hex(ORG), 'tables_bytes':4*184+2*184,'preconditions':'known vine root, target occupied in that vine; host G1 preliminary geometry','models':{}}
 total=0
 for kind in ('hybrid4x8',):
  g=t2d.Grid(kind)
  long=max((t2d.long_grow(g,seed,500) for seed in range(1,33)),key=lambda x:x[0])[1]
  # Also old 30-cell constructive fixt. Each cut creates fresh machine state.
  cases=[]
  for vine,path in enumerate(long):
   for p in path:
    cases.append(test_case(g,long,p,code))
  assert len(cases)==sum(map(len,long))
  if kind=='hybrid4x8':
   fixture0=[(13,r) for r in range(0,3)]+[(c,2) for c in range(12,8,-1)]+[(9,r) for r in range(3,11)]
   fixture1=[(13,r) for r in range(12,9,-1)]+[(c,10) for c in range(14,18)]+[(17,r) for r in range(9,1,-1)]
   fixt=[fixture0,fixture1]
   fx=[test_case(g,fixt,p,code) for path in fixt for p in path]
   assert len(fx)==30
  else:fx=[]
  out['models'][kind]={
   'eligible_cells':len(g.eligible),'bitmap_bytes':g.bytelen,'witness_paths_cells':[len(p) for p in long],
   'tested_all_cut_cells':len(cases),'all_correct':True,
   'min_cycles':min(x['cycles'] for x in cases),'max_cycles':max(x['cycles'] for x in cases),
   'worst':max(cases,key=lambda x:x['cycles']),
   'root_cut_cases':[x for x in cases if x['target'] in [list(g.roots[0]),list(g.roots[1])]],
   'tip_cut_cases':[x for x in cases if x['target'] in [list(p[-1]) for p in long if p]],
   'over_1984_count':sum(x['cycles']>1984 for x in cases),
   'fixture30_max_cycles':max(x['cycles'] for x in fx) if fx else None,
   'fixture30_over_1984_count':sum(x['cycles']>1984 for x in fx),
   'not_full_vblank_or_RIOT_or_render_timing':True
  }
  total+=len(cases)+len(fx)
 out['total_assembled_opcode_model_cut_tests']=total
 out['assessment']='FAIL: this example bitmap-only traversal routine is too slow for 1984-cycle VBlank quantum on tested long paths. No impossibility proof for bitmap-only approach or alternate schedule.'
 (ROOT/'T2E_OPCODE_RESULTS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'code_bytes':out['code_bytes'],'total_cases':total,'models':{k:{j:v[j] for j in ('witness_paths_cells','min_cycles','max_cycles','over_1984_count','fixture30_max_cycles')} for k,v in out['models'].items()}},indent=2))

if __name__=='__main__':main()
