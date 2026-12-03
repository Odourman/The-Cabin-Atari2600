#!/usr/bin/env python3
"""Reproduce HEALTH clock and unrestricted stress RNG exactly, qualify using
original B/C Contact filter, compare every included B state against v3.
Uses established py65 whole-phase harness; native calibration is separate."""
from pathlib import Path
import sys,json,random,collections,itertools,re,hashlib
ROOT=Path(__file__).resolve().parents[2]; I=Path(sys.argv[1]).resolve();T=Path(sys.argv[2]).resolve();E=Path(sys.argv[3]).resolve()
def load(path):
 s=(ROOT/'development/r5/z7_phase.py').read_text().split('for mode in (0,64,128,192):')[0]
 s=s.replace("root=Path(__file__).resolve().parents[2]/'fullgame'","root=Path("+repr(str(path))+")")
 a="        pc=c.pc;op=m[pc];addr=(m[pc+1] if op==0x85 else m[pc+1]+256*m[pc+2] if op==0x8d else None)"
 b="""        if hasattr(m,'labels') and (m.bank,c.pc) in m.labels:
            m.events.append([c.processorCycles,m.labels[m.bank,c.pc],c.x,c.y])
"""+a
 assert s.count(a)==1;s=s.replace(a,b)
 env={};exec(s,env);return env
envs={'B':load(E/'v2/fullgame'),'C':load(I/'C/fullgame'),'V3':load(E/'B/fullgame')}
persist=list(range(0x80,0x9b))+[0x99,0xa0,0xa1]+list(range(0xc0,0xe0))+[0xee,0xef]+list(range(0xf0,0xf5))
# exclude original render-only or obsolete alias slots in first interval?
# The selected interval includes persistent actor/vine/control state only
# except 0x9b onward, and previous renderer state retained equally.
def make(kind,raw,switch,fire,joy=255):
 e=envs[kind]
 class M(e['Mem']):
  def __init__(self):
   super().__init__();self.fire=fire;self.audio=[];self.labels={};self.events=[]
  def __getitem__(self,a):
   if a==12:return self.fire
   return super().__getitem__(a)
  def __setitem__(self,a,v):
   if 0x15<=a<=0x1a:self.audio.append((a,v))
   return super().__setitem__(a,v)
 m=M();m.m[128:256]=raw;m.m[0x282]=switch;m.m[0x280]=joy;m.m[12]=fire
 return m
def state(m):return bytes(m.m[a] for a in persist),m.audio
def frame(kind,raw,switch,fire,joy=255,trace=False):
 m=make(kind,raw,switch,fire,joy);e=envs[kind]
 if trace:
  for bank,labels in {3:'Game UpdateSound ClockTick MoveGirl MonsterStep CLDoorFast DoorTouch Contact FireSampled Attack AxeRect CLAxeGroup CLAxeLoop CLARun AttackVine WaitOver',1:'RectService RectRow CLService CLBodyLoop CLBRun CLCheck CLLookup CLHinge CLVector CLMask CLBodyNext CLBReturnHit'}.items():
   for name in labels.split():
    if name in e['S'][bank]:m.labels[(bank,e['S'][bank][name])]=name
 v=e['frame'](m);return v,m
summary={};rows=[];allmax=0;bad=0;different=0
def check(tag,raw,switch,fire=0,joy=255,trace=False):
 global allmax,bad,different
 before,old=frame('B',raw,switch,fire,joy,trace);after,new=frame('V3',raw,switch,fire,joy,trace)
 same=state(old)==state(new)
 different+=not same
 if not same:
  if different<=10:print('DIFF',tag,[(hex(a),old.m[a],new.m[a]) for a in persist if old.m[a]!=new.m[a]],old.audio,new.audio,flush=True)
 bad+=after[0]>2600 or after[1]>2150;allmax=max(allmax,after[1])
 r={'tag':tag,'before':before,'after':after,'same_state_audio':same,'ram':raw.hex(),'switch':switch,'fire':fire,'joy':joy}
 if trace:
  def trimmed(m):
   start=next((x[0] for x in m.events if x[1]=='Game'),0)
   return [[t[0]-start,*t[1:]] for t in m.events if t[0]>=start]
  r.update(before_trace=trimmed(old),after_trace=trimmed(new))
 rows.append(r);return r
# exact original witness dictionary: preserve all four + both original developer witnesses.
ns={};exec((ROOT/'analysis/health-cl1/timing.py').read_text().split("if sys.argv[1]=='make':")[0],ns)
for name,raw in ns['W'].items():
 r=check(name,bytes.fromhex(raw),255,trace=True);print('WITNESS',json.dumps(r),flush=True)
for k in ('B','C'):
 w=json.loads((T/f'{k}-targeted.json').read_text())['max_frame']
 r=check('targeted-'+k,bytes.fromhex(w['ram']),255,trace=True);print('WITNESS',json.dumps(r),flush=True)
for clock in (True,False):
 rng=random.Random(7389262288)
 for k in ('B','C'):
  counts=collections.Counter();worst=None;origworst=0
  raw=bytes.fromhex(json.loads((T/f'{k}-targeted.json').read_text())['max_frame']['ram'])
  for n in range(1600):
   m=make(k,raw,255,0);m.set('MinBin',12);m.set('SecBin',59);m.set('FrameCnt',59);m.set('Aim',rng.choice([2,2,3,4,5,6,7,0,1]));m.set('Tick',rng.choice([7,15,23,31,255,0,8,16,24]));m.set('Rand',rng.randrange(1,256));m.set('SndA',rng.randrange(5));m.set('SndB',rng.randrange(5));m.m[0x282]=rng.choice([191,255]);m.set('RunMode',m.m[0x282]&64)
   for i in range(2):
    m.set('Speed',rng.choice([91,121,153,187,201,249]),i);m.set('SpeedAcc',rng.choice([0,31,127,254,255]),i);m.set('ChaseDir',rng.randrange(4),i);m.set('MonX',5,i);m.set('DoorTimer',0,i);m.set('Timer',1,i)
    if n%4==0:
     m.set('MonsterX',max(0,min(88,m.get('MonsterX',i)+rng.randint(-3,3))),i);m.set('MonsterY',max(0,min(83,m.get('MonsterY',i)+rng.randint(-3,3))),i)
   if n%10==0:
    slot=(m.get('Tick')+1)&1;m.set('Tick',31 if slot==0 else 0);m.set('HP',0,slot);m.set('DoorTimer',1,slot);m.set('DoorOpen',0,slot)
   if clock:
    tick=m.get('Tick');total=46799-((46799-tick)%256);m.set('MinBin',total//3600);m.set('SecBin',total//60%60);m.set('FrameCnt',total%60)
    assert (3600*m.get('MinBin')+60*m.get('SecBin')+m.get('FrameCnt'))%256==tick
   raw2=bytes(m.m[128:256]);switch=m.m[0x282];old=make(k,raw2,switch,0);old.call('Contact',bank=3)
   if old.get('Dead'):counts['skipped_prior_lethal']+=1;continue
   tag=('clock' if clock else 'unrestricted')+'-'+k
   # Compare source-specific original matrix maxima as a reproduction check.
   v,_=frame(k,raw2,switch,0) if k=='C' else (None,None)
   r=check(tag,raw2,switch);orig=v if v is not None else r['before']
   counts['tested']+=1;counts['original_over2150']+=orig[1]>2150;counts['original_over2240']+=orig[1]>2240;origworst=max(origworst,orig[1]);counts['v3_over2150']+=r['after'][1]>2150;counts['v3_over2050']+=r['after'][1]>2050
   if worst is None or r['after'][1]>worst['after'][1]:worst=r
  assert counts['tested']==(1378 if k=='B' else 1385),(tag,counts)
  expected=(119,46,2437) if clock and k=='B' else (41,0,2218) if clock else (122,46,2465) if k=='B' else (47,3,2246)
  assert (counts['original_over2150'],counts['original_over2240'],origworst)==expected,(tag,counts,origworst,expected)
  summary[tag]={'counts':dict(counts),'original_max':origworst,'worst':worst}
  print('MATRIX',tag,json.dumps(summary[tag]),flush=True)
# Expanded simultaneous clock/progression/door/audio/rank/AI/attack cases:
# paired same-input and same-state comparison, regardless prior lethality.
raw=bytes.fromhex(ns['W']['Bclock']);rng=random.Random(7390704563)
for n in range(1600):
 m=make('B',raw,255,0)
 for k,v in [('GirlX',rng.choice([0,1,2,3,48,93,94,95,96])),('GirlY',rng.choice([0,1,24,32,40,42,56,57,88])),('MinBin',rng.choice([0,11,12,98,99])),('SecBin',59),('FrameCnt',59),('Aim',rng.randrange(8)),('Rand',rng.randrange(1,256)),('SndA',rng.randrange(9)),('SndB',rng.randrange(9)),('Tick',0)]:
  m.set(k,v)
 m.set('Tick',(3600*m.get('MinBin')+3599)%256)
 for i in range(2):
  m.set('HP',rng.choice([0,1,5]),i);m.set('DoorOpen',rng.randrange(2),i);m.set('DoorTimer',1,i);m.set('Speed',rng.choice([91,153,249]),i);m.set('SpeedAcc',rng.choice([0,127,255]),i);m.set('ChaseDir',rng.randrange(4),i);m.set('Timer',1,i)
  m.set('MonsterX',max(0,min(88,m.get('GirlX')+rng.randrange(-12,3))),i);m.set('MonsterY',max(0,min(83,m.get('GirlY')+rng.randrange(-18,12))),i)
 check('expanded',bytes(m.m[128:256]),rng.choice([191,255]),rng.choice([0,0,128]),rng.choice([255,0x7f,0xbf,0xdf,0xef]))
(E/'stress-results.json').write_text(json.dumps({'summary':summary,'cases':len(rows),'max_v3_os':allmax,'budget_failures':bad,'persistent_audio_mismatches':different,'v3_phase_stats':dict(envs['V3']['stats'])},indent=2))
(E/'stress-cases.json').write_text(json.dumps(rows,indent=2));print('STRESS_END',len(rows),allmax,bad,different,flush=True)
assert not bad and not different
