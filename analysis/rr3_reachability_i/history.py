"""Necessary history constraints, not a global reachability solver."""
import sys,json,collections
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'audit'));import model as m
w=json.loads((D.parent/'audit/predecessor_native.json').read_text());q=next(q for q in w if q['tag']=='rr3' and q['mode']=='normal' and q['n']==12);b=bytes.fromhex(q['pre']);t=3600*b[66]+60*b[67]+b[68];assert t%256==b[22]
assert b[69:71]==bytes([3,3]) and b[79:83]==bytes([223,223,255,255]) and b[83:85]==b'\0\0'
rng=lambda v:(v>>1)^(0xb4 if v&1 else 0)
v=1;seen=set()
while v not in seen:seen.add(v);v=rng(v)
assert len(seen)==255 and v==1
birth={}
for mode in ('normal','expert'):
 hits=[]
 for minute in range(b[66]+1):
  for v in range(1,256):
   a=rng(v);s=rng(a);d=rng(s);hp=1+sum((a&63)>=k for k in (34,54,62,63));hp=min(5,hp+(s<min(32*minute,252)));speed=148+4*minute+(d&31)+16*(mode=='expert')
   if speed==223:hits.append(dict(minute=minute,previous_rng=v,draws=[a,s,d],hp=hp))
 birth[mode]=dict(speed223=hits,hp5=[x for x in hits if x['hp']==5])
 # Necessary age in each slot: speed add occurs once per active non-stun OS; spawn itself doesn't add.
 for slot in (0,1):
  opts=[u for u in range(256) if u*223%256==255];assert opts==[225]
  # At most 2 hits (hp<=5, current3), each stun<=12 OS services. Spawn must satisfy tick&31==slot.
  skips=[s for s in range(25) if (225+s)%32==(t-slot)%32];assert skips==[14-slot]
  opts=[]
  for age in range(225+skips[0],t+1,256):
   born=t-age;minute=born//3600
   if minute in {x['minute'] for x in birth[mode]['hp5']}:opts.append(dict(birth=born,minute=minute,age=age))
  birth[mode][str(slot)]=dict(skipped=skips[0],birth_options=opts)
  assert all((t-x['age'])%32==slot for x in opts)
 # AntiSync: an empty other slot has positive DoorTimer; birth raises it to >=2 for slot1.
 # Adjacent slot0 then slot1 births are excluded, but other pairs survive the necessary test.
 a0=birth[mode]['0']['birth_options'];a1=birth[mode]['1']['birth_options'];pairs=[(x['birth'],y['birth']) for x in a0 for y in a1];adjacent=[p for p in pairs if p[1]==p[0]+1]
 birth[mode]['pair_counts']=dict(total=len(pairs),immediate_0_to_1_excluded=len(adjacent),remaining=len(pairs)-len(adjacent))
 for x in birth[mode]['hp5']:
  z=x['draws'][2];n=0
  while z!=b[21]:z=rng(z);n+=1;assert n<255
  x['rng_steps_to_entry_mod255']=n
# Two nonlethal hits: VBLANK first hit at entry tick T; OS increments tick before decrementing Stun.
# Once second hit gap exceeds first stun expiry, total skipped >=22; enumerate 2..25 and prove tail separately.
gaps={}
for slot in (0,1):
 cases=[];nonover=[]
 for first in (0,1):
  for gap in range(2,26):
   stun=0;skips=0
   for frame in range(first,first+gap+25):
    if frame in (first,first+gap):stun=6
    if stun:
     skips+=1
     if (frame+1)%2==slot:stun-=1
   if skips==14-slot:cases.append(dict(first_entry_tick_parity=first,gap=gap))
   if gap>=12:nonover.append(skips)
 gaps[str(slot)]=dict(allowed=cases,min_nonoverlap=min(nonover))
# Rank caches: execute original unmodified SyncTip for each owner against witness entry.
cache=[]
for slot in (0,1):
 c=m.CPU();c.prepare(b);c.bank=1;c.x=slot;c.pc=m.S[1]['SyncTip'];c.push(0x20);c.push(0xff)
 while c.pc!=0x2100:c.step();assert c.cy<1000
 assert c.get('Limit',slot)==b[4+slot] and c.get('Partial',slot)==b[6+slot]
 cache.append(dict(slot=slot,path=b[slot]>>4,length=b[2+slot],limit=b[4+slot],partial=b[6+slot],cycles=c.cy))
# Actual prior local successor witnesses from sealed evidence: exact all 128 RAM and both phase polls.
local=[]
for p in w:
 if p['n']!=12:continue
 c=m.CPU();a=bytes.fromhex(p['post']);s=63 if p['mode']=='normal' else 127;res=c.full(bytes.fromhex(p['pre']),p['joy'][0],s,a[110]);assert res[:2]==tuple(x[1] for x in p['poll']) and bytes(c.mem[128:256])==a
 local.append(dict(mode=p['mode'],tag=p['tag'],result=res,exact_ram=True,injected=False,previous_frame_injected=True))
out=dict(clock=t,tick=b[22],lfsr_period=len(seen),birth=birth,stun_gaps=gaps,rank_cache=cache,local_reproduction=local,scope='stable difficulty history, unsaturated clock, live monster born through EnterMonster; no proof of joint RNG/position/inputs')
(D/'history_results.json').write_text(json.dumps(out,indent=2));print('clock',t,'tick',b[22],'period',len(seen),'cache',cache,'gaps',gaps,'local',local)
for mode,data in birth.items():print(mode,len(data['speed223']),data['hp5'],[(k,len(data[k]['birth_options']),data[k]['birth_options'][0],data[k]['birth_options'][-1]) for k in ('0','1')])
