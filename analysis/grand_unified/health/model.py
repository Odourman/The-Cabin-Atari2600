import cpu_core as core
import re, json, collections, hashlib
from pathlib import Path
D=Path(__file__).parent; B=D/'gfx/source/fullgame/build'
S=[{k:int(a,16) for k,a in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',(B/f'bank{i}.sym').read_text(),re.M)} for i in range(4)]
ROM=(B/'TheCabin_NTSC_F6.bin').read_bytes(); assert hashlib.sha256(ROM).hexdigest()=='743165a988654031113feb2e841dbdb96df4e1efa871d94ba0e78da119af28b6'
core.S=S;core.ROM=ROM
class CPU(core.CPU):
 def __init__(self,overlay=None):super().__init__();self.overlay=overlay or {};self.fire=128;self.switch=255;self.joy=255;self.trace=[];self.profile=collections.Counter();self.calls=[];self.callstack=[];self.rects=[];self.phase_name='';self.timer=0;self.trace_enabled=False
 def read(self,a):
  if a==12:return self.fire
  if a==0x282:return self.switch
  if a==0x280:return self.joy
  if a>=0xf000 and (self.bank,a) in self.overlay:return self.overlay[self.bank,a]
  return super().read(a)
 def write(self,a,v):
  if a==12: self.writes.append((a,v&255,self.cy));return
  super().write(a,v)
  if a==0x296:self.timer=self.cy
  if a==2 and self.phase_name=='full':
   if self.visible and self.lastws is not None:self.maxline=max(self.maxline,self.cy-self.lastws)
   self.cy+=(-self.cy)%76;self.lastws=self.cy
  if a==1 and self.phase_name=='full':
   if v==0:self.visible=True;self.visstart=self.cy
   elif self.visible:self.visible=False;self.vislength=(self.cy-self.visstart)//76
 def step(self):
  pc=self.pc;bank=self.bank;op=self.read(pc);t=self.cy;sp=self.sp
  if self.trace_enabled:self.trace.append((bank,pc,op,t,self.a,self.x,self.y,self.c,self.z,self.n,self.v,self.sp))
  if op in (0x06,0x26,0x46,0x66,0x16,0x36,0x56,0x76,0x0e,0x2e,0x4e,0x6e,0x1e,0x3e,0x5e,0x7e):
   self.fetch();ad=self.fetch() if op&15==6 else self.word();self.cy+=5 if op&15==6 else 6
   if op&16:ad=(ad+self.x)&(255 if op&15==6 else 65535);self.cy+=1
   v=self.read(ad);c=self.c;mode=(op>>5)&3
   if mode<2:self.c=v>>7;v=self.nz((v<<1)|(c if mode==1 else 0))
   else:self.c=v&1;v=self.nz((v>>1)|((c<<7) if mode==3 else 0))
   self.write(ad,v)
  elif op in (0x78,0xd8,0x58,0xb8,0x9a,0xba,0x08,0x28):
   self.fetch();self.cy+=2
   if op==0xb8:self.v=0
   elif op==0x9a:self.sp=self.x
   elif op==0xba:self.x=self.nz(self.sp)
   elif op==0x08:self.push(0x30|self.c|(self.z<<1)|(self.v<<6)|(self.n<<7));self.cy+=1
   elif op==0x28:p=self.pop();self.c=p&1;self.z=(p>>1)&1;self.v=(p>>6)&1;self.n=p>>7;self.cy+=2
  else:super().step()
  self.profile[(bank,pc)]+=self.cy-t
  if op==0x20:
   name=next((k for k in ('MoveGirl','MonsterStep','ToRect','ToCollision','UpdateSound','ClockTick','PlaySfx','NextRand') if S[bank].get(k)==self.pc),None)
   self.callstack.append((name,bank,pc,t,sp))
   if name=='ToRect':self.rects.append(dict(start=t,ram=bytes(self.mem[128:256]).hex(),caller=pc))
  if op==0x60 and self.callstack:
   name,b,p,t0,s=self.callstack.pop();assert self.sp==s,(name,p,sp,self.sp,s)
   if name:self.calls.append(dict(name=name,bank=b,caller=p,start=t0,end=self.cy,cycles=self.cy-t0))
 def prepare(self,raw,joy=223,switch=255,fire=128):
  self.reset();self.trace=[];self.calls=[];self.callstack=[];self.rects=[];self.profile=collections.Counter();self.mem[128:256]=raw;self.joy=joy;self.switch=switch;self.fire=fire
 def full(self,raw,joy=223,switch=255,fire=128):
  self.prepare(raw,joy,switch,fire);self.phase_name='full';self.bank=0;self.pc=S[0]['Frame'];self.timer=0;self.visible=False;self.lastws=None;self.maxline=0;self.vislength=0;self.vb=None
  while not(self.bank==3 and self.pc==S[3]['WaitOver']):
   if (self.bank==0 and self.pc==S[0]['WaitBlank']) or (self.bank==3 and self.pc==S[3]['ResultWaitBlank']):self.vb=self.cy-self.timer+4;self.cy=max(self.cy,self.timer+43*64);self.mem[0x285]=128
   self.step();assert self.cy<24000,(self.bank,hex(self.pc),self.cy)
  assert self.sp==255
  return self.vb,self.cy-self.timer+4,self.maxline,self.vislength,256-self.low
 def game(self,raw,joy=223,switch=255,fire=128):
  self.prepare(raw,joy,switch,fire);self.phase_name='game';self.bank=3;self.pc=S[3]['Game'];self.cy=10;self.a=255;self.y=100;self.c=1;self.n=1;self.z=0
  while self.pc!=S[3]['WaitOver'] or self.bank!=3:self.step();assert self.cy<10000
  assert self.sp==255
  return self.cy+4
if __name__=='__main__':
 for w in json.load(open(D/'pc/final-causal-controls.json')):
  for p in w['phases']:
   c=CPU();g=c.full(bytes.fromhex(p['before']),*w['input']);diff=[(hex(i+128),a,b) for i,(a,b) in enumerate(zip(bytes.fromhex(p['after']),c.mem[128:256])) if a!=b];print(w['name'],g,p['vb'],p['os'],diff[:10],len(diff));assert g[:2]==(p['vb'],p['os']) and not diff
