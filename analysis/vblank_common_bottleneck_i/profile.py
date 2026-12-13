import sys, pathlib,json,gzip,collections,hashlib
D=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(D/'core'));import model_rr2 as m
m.configure('combined');assert hashlib.sha256(m.ROM).hexdigest()=='e1af5d05f5c10c8f45b2ed37ec924bc5618d1f955d76be04587d2a9ca17a870a'
def rows(p):
 prev=None; poll=[]; read={}; joy=[]; sw=[]; out={}
 for l in gzip.open(p/'tia.log.gz','rt'):
  q=l.strip().split(',');k=q[0]
  if k=='H5_FIXTURE_READBACK':read[int(q[1])]=bytes.fromhex(q[2])
  elif k=='HEALTH_TIMINT':poll.append(list(map(int,q[1:5])))
  elif k=='H5_RIOT_INPUT':(joy if q[2]=='640' else sw).append(int(q[3]))
  elif k=='CABIN_FRAME':
   n=int(q[1]);r=bytes.fromhex(q[3]);out[n]=(read[n]+prev[117:] if n in read and prev else prev,r,poll,joy,sw);prev=r;poll=[];joy=[];sw=[]
 return out
# Selected entry/loop markers, not inferred from arbitrary labels/aliases.
names={0:'AfterLogic VineAudio Position PosLoop PrepareWideObject WaitBlank DiagonalSeamPrepare',1:'CLService CLBodyLoop CLCheck CLBodyNext CLBReturnHit RectService RectRow RectUpper RectHit CaptureHitIndex RectMiss Cut ChooseAlternate AltLoop AltEligible SyncTip SyncRow SyncBottom RegrowSelect Random Logic LogicDone',2:'DurabilityService DurableOuter DurableMiddle DurableInner',3:'SelectRender CLDoorFast DoorTouch FireSampled Attack CLAttackRect CLAttackRectX CLAxePrepared CLAxeLoop CLARun CLAMask CLANext CLAHit AttackNoMonster Contact AttackVine ShowAxe ShowMonster GfxSelect ObjectSelect SetObject CLAXOK CLAYOK CLAEmpty'}
marks={(b,m.S[b][n]):n for b,ns in names.items() for n in ns.split() if n in m.S[b]}
class C(m.CPU):
 def full(self,raw,joy=223,switch=255,fire=128):
  self.prepare(raw,joy,switch,fire);self.phase_name='full';self.bank=0;self.pc=m.S[0]['Frame'];self.timer=0;self.visible=False;self.lastws=None;self.maxline=0;self.vislength=0;self.vb=None
  while not(self.bank==3 and self.pc==m.S[3]['WaitOver']):
   if (self.bank==0 and self.pc==m.S[0]['WaitBlank']) or (self.bank==3 and self.pc==m.S[3]['ResultWaitBlank']):
    self.pre_poll=self.cy;self.vb=self.cy-self.timer+4;self.cy=max(self.cy,self.timer+43*64);self.mem[0x285]=128
   self.step();assert self.cy<24000
  assert self.sp==255
  return self.vb,self.cy-self.timer+4,self.maxline,self.vislength,256-self.low
 def step(self):
  if self.trace_enabled:
   self.states.append(bytes(self.mem[128:256]).hex())
  super().step()
 def prepare(self,*args,**kwargs):
  super().prepare(*args,**kwargs);self.states=[]

def profile(raw,post,poll,joy,sw):
 c=C();c.trace_enabled=True;pred=c.full(raw,joy[-1] if joy else 255,sw[-1],post[110]);assert pred[:2]==tuple(p[1] for p in poll) and bytes(c.mem[128:256])==post
 t=c.trace;start=None;end=None;waits=[];entries=[];ins=[];counts=collections.Counter();costs=collections.Counter();stack=[];calls=[];gates=[];pages=[]
 for i,(b,pc,op,cy,*regs) in enumerate(t[:-1]):
  a=b*4096+(pc&4095);nxt=c.pre_poll if t[i+1][:2]==(0,m.S[0]['WaitBlank']) else t[i+1][3];dt=nxt-cy
  if start is None and op==0x8d and m.ROM[a+1:a+3]==b'\x96\x02':start=cy+4;continue
  if start is None:continue
  if b==0 and pc==m.S[0]['WaitBlank']:end=c.pre_poll;break
  nm=marks.get((b,pc));ram=c.states[i]
  if nm:entries.append(dict(name=nm,bank=b,pc=f'{pc:04X}',t=cy-start,regs=regs,ram=ram))
  wait=0
  if op in (0x85,0x86,0x84) and m.ROM[a+1]==2:wait=dt-3;waits.append([cy+3-start,nxt-start,wait])
  work=dt-wait;counts[(b,pc,op)]+=1;costs[(b,pc,op)]+=work
  ins.append(dict(b=b,pc=pc,op=op,t=cy-start,work=work,wait=wait,regs=regs,ram=ram))
  if op==0x20:stack.append(dict(bank=b,pc=f'{pc:04X}',target=f'{t[i+1][1]:04X}',target_name=marks.get((t[i+1][0],t[i+1][1]),''),start=cy-start,child_work=0,child_wait=0))
  if b!=t[i+1][0]:gates.append([cy-start,b,t[i+1][0],f'{pc:04X}',work])
  if stack:
   stack[-1]['child_work']+=work;stack[-1]['child_wait']+=wait
  if op==0x60 and stack:
   k=stack.pop();k['end']=nxt-start;k['exclusive']=k['child_work'];k['inclusive']=k['end']-k['start']-k['child_wait'];calls.append(k)
   if stack:stack[-1]['child_wait']+=k['child_wait']
  if op in (0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0) and dt==4:pages.append([b,f'{pc:04X}','branch',cy-start])
  elif op in (0xbc,0xbe) and dt==5:pages.append([b,f'{pc:04X}','indexed_ldxy',cy-start])
  elif op&3==1 and ((op>>2)&7) in (4,6,7) and op>>5!=4 and dt==(6 if ((op>>2)&7)==4 else 5):pages.append([b,f'{pc:04X}','indexed',cy-start])
 assert not stack and end-start+4==pred[0] and sum(costs.values())+sum(x[2] for x in waits)+4==pred[0],(stack,end,start,pred,sum(costs.values()),waits)
 return dict(pred=pred,waits=waits,entries=entries,calls=calls,gates=gates,pages=pages,pc_costs=[[*k,counts[k],v] for k,v in costs.items()],ins=ins,pre=raw.hex(),post=post.hex(),poll=poll,joy=joy,sw=sw)
if __name__=='__main__':
 out={}
 for mode in ('normal','expert'):
  data=rows(D/'recheck/native'/('combined_closure_'+mode))
  for n in (11,13,14,15):
   k=f'{mode}_{n}';v=profile(*data[n]);out[k]=v
   print(k,'VB/OS',v['pred'][:2],'waits',v['waits'],'gates',len(v['gates']),'crossings',len(v['pages']))
   print('  ',[(e['name'],e['t']) for e in v['entries'] if e['name'] not in ('CLBodyLoop','CLAxeLoop','CLCheck','CLBodyNext','CLANext','CLARun','CLAMask','RectRow','RectUpper','SyncRow','SyncBottom','PosLoop','AltEligible','AltLoop')])
   print('  ',[(c['target_name'] or c['target'],c['inclusive'],c['exclusive']) for c in v['calls']])
 (D/'results/profiles.json').write_text(json.dumps(out))
