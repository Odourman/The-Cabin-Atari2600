"""Independent small NMOS 6502 instruction runner for selected frozen-ROM routines.
No TIA emulation, no RIOT timer emulation, no decimal arithmetic; fail on unsupported opcode.
"""
from pathlib import Path
import re, json, itertools as it, collections, hashlib
D=Path(__file__).parent
# ALU group1: ORA AND EOR ADC STA LDA CMP SBC.
class CPU:
 def __init__(self):self.mem=bytearray(1024);self.bank=3;self.reset();self.mem[0x282]=255;self.mem[0x280]=255
 def reset(self):self.a=self.x=self.y=self.c=self.z=self.n=self.v=0;self.sp=255;self.cy=0;self.low=255;self.writes=[]
 def read(self,a):
  if 0xfff6<=a<=0xfff9:self.bank=a-0xfff6
  if a>=0xf000:return ROM[self.bank*4096+a-0xf000]
  if 0x180<=a<=0x1ff:a-=0x100
  return self.mem[a]
 def write(self,a,v):
  if 0x180<=a<=0x1ff:a-=0x100;self.low=min(self.low,a);assert a>=0xf5,(hex(a),hex(self.pc))
  self.mem[a]=v&255
  if a<0x2d:self.writes.append((a,v&255,self.cy))
 def get(self,k,i=0):return self.mem[S[3][k]+i]
 def put(self,k,v,i=0):self.mem[S[3][k]+i]=v&255
 def nz(self,v):v&=255;self.z=int(v==0);self.n=v>>7;return v
 def fetch(self):v=self.read(self.pc);self.pc=(self.pc+1)&65535;return v
 def word(self):l=self.fetch();return l|(self.fetch()<<8)
 def push(self,v):self.write(0x100+self.sp,v);self.sp=(self.sp-1)&255
 def pop(self):self.sp=(self.sp+1)&255;return self.read(0x100+self.sp)
 def cmp(self,a,b):self.c=int(a>=b);self.nz(a-b)
 def adc(self,b):r=self.a+b+self.c;self.v=int(bool((~(self.a^b)&(self.a^r))&128));self.c=int(r>255);self.a=self.nz(r)
 def step(self):
  pc=self.pc;op=self.fetch();self.cy+=2
  if op&3==1:
   inst=op>>5;mode=(op>>2)&7;extra=0
   if mode==0:z=(self.fetch()+self.x)&255;ad=self.read(z)|(self.read((z+1)&255)<<8);extra=4
   elif mode==1:ad=self.fetch();extra=1
   elif mode==2:ad=None;b=self.fetch()
   elif mode==3:ad=self.word();extra=2
   elif mode==4:z=self.fetch();base=self.read(z)|(self.read((z+1)&255)<<8);ad=(base+self.y)&65535;extra=3+(inst==4 or base>>8!=ad>>8)
   elif mode==5:ad=(self.fetch()+self.x)&255;extra=2
   else:base=self.word();ad=(base+(self.y if mode==6 else self.x))&65535;extra=2+(inst==4 or base>>8!=ad>>8)
   self.cy+=extra
   if inst==4:self.write(ad,self.a);return
   if ad is not None:b=self.read(ad)
   if inst==0:self.a=self.nz(self.a|b)
   elif inst==1:self.a=self.nz(self.a&b)
   elif inst==2:self.a=self.nz(self.a^b)
   elif inst==3:self.adc(b)
   elif inst==5:self.a=self.nz(b)
   elif inst==6:self.cmp(self.a,b)
   else:self.adc(b^255)
   return
  if op in (0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0):
   off=self.fetch();cond={0x10:not self.n,0x30:self.n,0x50:not self.v,0x70:self.v,0x90:not self.c,0xb0:self.c,0xd0:not self.z,0xf0:self.z}[op]
   if cond:
    dest=(self.pc+off-(256 if off&128 else 0))&65535;self.cy+=1+(dest>>8!=self.pc>>8);self.pc=dest
   return
  if op==0x20:dest=self.word();ret=(self.pc-1)&65535;self.push(ret>>8);self.push(ret&255);self.pc=dest;self.cy+=4;return
  if op==0x60:l=self.pop();self.pc=((self.pop()<<8)|l)+1;self.cy+=4;return
  if op==0x4c:self.pc=self.word();self.cy+=1;return
  if op in (0x18,0x38):self.c=int(op==0x38);return
  if op==0xea:return
  if op==0x48:self.push(self.a);self.cy+=1;return
  if op==0x68:self.a=self.nz(self.pop());self.cy+=2;return
  if op==0xaa:self.x=self.nz(self.a);return
  if op==0xa8:self.y=self.nz(self.a);return
  if op==0x8a:self.a=self.nz(self.x);return
  if op==0x98:self.a=self.nz(self.y);return
  if op==0xca:self.x=self.nz(self.x-1);return
  if op==0x88:self.y=self.nz(self.y-1);return
  if op==0xe8:self.x=self.nz(self.x+1);return
  if op==0xc8:self.y=self.nz(self.y+1);return
  if op in (0x24,0x2c):b=self.read(self.fetch() if op==0x24 else self.word());self.z=int((self.a&b)==0);self.n=b>>7;self.v=(b>>6)&1;self.cy+=1+(op==0x2c);return
  if op in (0x0a,0x4a,0x2a,0x6a):
   a=self.a;oldc=self.c
   if op in (0x0a,0x2a):self.c=a>>7;self.a=self.nz((a<<1)|(oldc if op==0x2a else 0))
   else:self.c=a&1;self.a=self.nz((a>>1)|((oldc<<7) if op==0x6a else 0))
   return
  if op in (0xa0,0xa2,0xa4,0xa6,0xb4,0xb6,0xac,0xae,0xbc,0xbe):
   typ=op&3;reg='y' if typ==0 else 'x';idx=self.x if reg=='y' else self.y
   if op in (0xa0,0xa2):b=self.fetch()
   elif op in (0xa4,0xa6):b=self.read(self.fetch());self.cy+=1
   elif op in (0xb4,0xb6):b=self.read((self.fetch()+idx)&255);self.cy+=2
   elif op in (0xac,0xae):b=self.read(self.word());self.cy+=2
   else:base=self.word();ad=base+idx;b=self.read(ad);self.cy+=2+(ad>>8!=base>>8)
   setattr(self,reg,self.nz(b));return
  if op in (0x84,0x86,0x94,0x96,0x8c,0x8e):
   reg='y' if op&3==0 else 'x';idx=self.x if reg=='y' else self.y
   if op in (0x84,0x86):ad=self.fetch();self.cy+=1
   elif op in (0x94,0x96):ad=(self.fetch()+idx)&255;self.cy+=2
   else:ad=self.word();self.cy+=2
   self.write(ad,getattr(self,reg));return
  if op in (0xc0,0xe0,0xc4,0xe4,0xcc,0xec):
   a=self.x if op&0x20 else self.y
   if op&15==0:b=self.fetch()
   elif op&15==4:b=self.read(self.fetch());self.cy+=1
   else:b=self.read(self.word());self.cy+=2
   self.cmp(a,b);return
  if op in (0xe6,0xf6,0xee,0xfe,0xc6,0xd6,0xce,0xde):
   if op&15==6:ad=self.fetch();self.cy+=3
   else:ad=self.word();self.cy+=4
   if op&16:ad=(ad+self.x)&(255 if op&15==6 else 65535);self.cy+=1
   self.write(ad,self.nz(self.read(ad)+(1 if op&32 else -1)));return
  raise RuntimeError(f'Unsupported opcode {op:02x} bank {self.bank} at {pc:04x}')
 def call(self,k,x=0,y=0,a=0,bank=3):
  self.reset();self.bank=bank;self.x=x;self.y=y;self.a=a;self.pc=S[bank][k];self.push(1);self.push(255)
  while self.pc!=0x200:
   self.step();assert self.cy<20000,(k,hex(self.pc))
  assert self.sp==255
  return self.cy
