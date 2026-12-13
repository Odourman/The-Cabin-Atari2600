#!/usr/bin/env python3
"""Read-only TI diagnostic audit. Run from a directory containing prior phaseb/a and phaseb/iii, or set --root. No ROM writes."""
import argparse,collections,csv,hashlib,itertools,json,math,sys,zipfile,gzip, pathlib
from pathlib import Path
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=P.parent/'phaseb');ap.add_argument('--archives',type=Path,default=P.parent);ap.add_argument('--output',type=Path,default=P/'results');ap.add_argument('--skip-archive-check',action='store_true');args=ap.parse_args() if __name__=='__main__' else ap.parse_args([]);A=args.root/'a';I=args.root/'iii';O=args.output;O.mkdir(parents=True,exist_ok=True)
TI=A/'TI';rom=(TI/'build/TheCabin_NTSC_F6.bin').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(rom)=='602298c417f70cf99c2325f5feef20709be98d7b6ae71e6f8d15385542232223'
archives={'THE_CABIN_PHASE_A_EVIDENCE.zip':'c6fab40f04818f0fd3b40dd5da643868af51d98087fcd0404116b3ce7e56a8d5','THE_CABIN_PHASE_B_CORRECTIVE_EVIDENCE.zip':'013d38772ddeec32a94b07993c45edbe26f569a4b84fe63163fe7721d19244ae','THE_CABIN_OPT_II_TAKEOVER_RECHECK.zip':'1bceba1d8e4dde756bf218df4658f3e54007287e63d876b0650ec39be437ee88','VBLANK_OPT_III_SOURCE.zip':'19e177015ab44f6371548e8dda175ca725b5c89171d4565b2c4bfcb714f2d0fd','VBLANK_OPT_III_TECHNICAL.zip':'e632e81528b52150502bdf9025ea42499011bdc3c64359a772a7db1616f1dad5','THE_CABIN_VBLANK_OPT_II_CORE.zip':'119f687fd8894d33cdd0afaa1d69b5653c95a106bbeda05569631f3791667722'}
def readj(p):return json.loads(Path(p).read_text())
def save(n,v): (O/n).write_text(json.dumps(v,indent=2)+'\n')
if __name__=='__main__' and not args.skip_archive_check:
 receipts={}
 for n,h in archives.items():
  p=args.archives/n; assert sha(p.read_bytes())==h,n
  with zipfile.ZipFile(p) as z:
   m=json.loads(z.read('MANIFEST.json')); assert z.testzip() is None
   for row in m:
    b=z.read(row['path']); assert len(b)==row['bytes'] and sha(b)==row['sha256'],(n,row['path'])
    # Match exact extracted files that are consumed, where present. Do not compare overlapping derived artifacts from other archives.
    if n=='THE_CABIN_PHASE_A_EVIDENCE.zip' and (row['path'].startswith('TI/') or row['path'].startswith('native/natural_')):
     p=A/row['path']; assert p.exists() and sha(p.read_bytes())==row['sha256'],str(p)
    if n=='THE_CABIN_PHASE_B_CORRECTIVE_EVIDENCE.zip' and (row['path'].startswith('review/') and row['path'].endswith('.json')):
     p=I/row['path']; assert p.exists() and sha(p.read_bytes())==row['sha256'],str(p)
    if n=='THE_CABIN_OPT_II_TAKEOVER_RECHECK.zip' and row['path'].startswith('native/combined_') and row['path'].endswith('/tia.log.gz'):
     p=I/'takeover'/row['path']; assert p.exists() and sha(p.read_bytes())==row['sha256'],str(p)
    if n=='VBLANK_OPT_III_TECHNICAL.zip' and row['path'] in ('core/model_rr2.py','core/cpu_core.py','full_model.py','core/health/closure/audit/local_rr3.json','core/dev/raw_research/continuation/runs/timing_repro_final_A_normal_P04_704151/commands.bin'):
     p=I/row['path']; assert p.exists() and sha(p.read_bytes())==row['sha256'],str(p)
   receipts[n]={'sha256':h,'entries':len(m)}
 save('receipts.json',receipts)
# Symbols tied to the exact archived assembled bytes.
import re
S=[{k:int(a,16) for k,a in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',(TI/'build'/f'bank{i}.sym').read_text(),re.M)} for i in range(4)]
def R(b,k,i=0): return rom[b*4096+S[b][k]-0xf000+i]
def get(r,k,i=0):return r[S[3][k]-128+i]
def step(x):return (x>>1)^(0xb4 if x&1 else 0)
# Full nonzero LFSR cycle and correlated 3 draws at birth. No assumed RNG seed distribution.
x=1;seen=set()
while x not in seen:seen.add(x);x=step(x)
assert x==1 and len(seen)==255 and 0 not in seen
birth={}
for minute in range(15):
 for mode in (0,1):
  pairs=set()
  for x in seen:
   a=step(x);b=step(a);c=step(b);hp=1+sum((a&63)>=k for k in (34,54,62,63));hp+=int(b<R(3,'C1Threshold',minute) and hp<5)
   speed=R(3,'C1SpeedBase',minute)+(c&31)+16*mode;pairs.add((speed,hp))
  birth[minute,mode]=pairs
if __name__=='__main__':save('birth_relation.json',{f'{m}:{d}':sorted(v) for (m,d),v in birth.items()})
# Full rank cache reconstruction directly from frozen table bytes.
cache={}
for owner in (0,1):
 for path in range(owner*8,owner*8+8):
  base=path*16;plen=R(1,'PathLength',path);ptr=R(1,'PrefixLo',path)+256*R(1,'PrefixHi',path)
  for n in range(plen+1):
   limit=base+(12 if owner else 0);partial=0
   if n:
    partial=rom[4096+ptr-0xf000+n-1];d=-1 if owner else 1
    while R(1,'Entries',limit+d)<n:limit+=d
   cache[owner,base,n]=(limit,partial)
# Exact sound superset for every normal phase, not inferred from randomized probes.
sfx=[(R(3,'SfxVol',i),R(3,'SfxLen',i)) for i in range(9)];sa={0}
for v in [n for vol,n in sfx if vol<128]+[0x34,0x64]:sa.update(range(v&240,v+1))
sb_live=max(n for i,(vol,n) in enumerate(sfx) if vol>=128 and i!=5)
assert sb_live==18
assert all(R(b,k,i)%2==0 for b,k in [(3,'DXLow'),(3,'DYLow'),(2,'H5DXLow'),(2,'H5DYLow')] for i in range(32))
# Necessary predicates for initialized live state at Frame entry. No assertion about reset/dead or arbitrary intra-frame scratch.
def flags(r):
 g=lambda k,i=0:get(r,k,i);hard=[];phase=[];hist=[];unknown=[]
 if g('InitFlag')!=1 or g('Dead')!=0:return [],[],[],['not_initialized_live']
 def ck(test,name,group=hard):
  if not test:group.append(name)
 ck(g('Rand')!=0,'rng_nonzero');ck(g('RunMode') in (0,64,128,192),'runmode_bits')
 ck(g('MinBin')<=99 and g('SecBin')<=59 and g('FrameCnt')<=59,'clock_range')
 n=3600*g('MinBin')+60*g('SecBin')+g('FrameCnt');saturated=(g('MinBin'),g('SecBin'))==(99,59)
 if not saturated:ck(g('Tick')==n%256,'tick_clock',phase)
 else:unknown.append('saturated_clock_tick_history')
 ck(g('GirlX')<=96 and g('GirlY')<=88,'girl_bounds');ck(g('XFrac')%2==g('YFrac')%2==0,'girl_fraction_parity')
 ck(g('Aim')<8 and g('SwingAim')<8 and g('Facing') in (0,8),'aim_facing')
 ck(g('MonDir')<3,'rr3_selector_range');ck(g('PrevFire') in (0,1),'prev_fire_live');ck(g('Swing')<=5,'swing_at_frame',phase)
 ck(g('Walk')<=1,'walk_range');ck(g('SndA') in sa,'soundA');ck(g('SndB')<=sb_live,'soundB_live')
 if n>1:ck(g('GRFlags') in (128,129),'pending_flags_at_frame',phase)
 lock=(g('Swing')>0 or (g('Input')<128 and g('PrevFire')==0))
 if lock and n>0:ck(g('Walk')==0,'attack_lock_walk',phase)
 for j in (0,1):
  hp=g('HP',j);speed=g('Speed',j);stun=g('Stun',j);dt=g('DoorTimer',j)
  ck(hp<=5,f'hp_{j}');ck(stun<=(6 if hp else 18),f'stun_{j}');ck(g('Knock',j)<8,f'knock_{j}')
  ck(g('MonsterX',j)<=88 and g('MonsterY',j)<=83,f'monster_bounds_{j}');ck(g('ChaseDir',j)<4,f'chase_dir_{j}')
  ck(g('DoorOpen',j) in (0,1),f'door_bool_{j}')
  if not hp:ck(dt!=0,f'empty_timer_nonzero_{j}')
  ck(g('SpeedAcc',j)%math.gcd(speed,256)==0,f'speed_acc_congruence_{j}')
  if hp or speed:
   poss=[(mi,d,h) for mi in range(min(g('MinBin'),14)+1) for d in (0,1) for s,h in birth[mi,d] if s==speed and h>=hp]
   ck(bool(poss),f'birth_joint_any_mode_{j}')
   if g('RunMode') in (0,64):
    d=int(bool(g('RunMode')&64));ck(any(dd==d for mi,dd,h in poss),f'birth_joint_stable_mode_{j}',hist)
  else:ck(stun==0 and g('SpeedAcc',j)==0,f'never_spawned_{j}')
  # At preceding overscan movement locked, no move, and no new spawn at this tick.
  # Need Frame-entry phase with uninterrupted live loop beyond first service.
  if n>1 and g('GRFlags') in (128,129) and lock and g('Walk')==0 and g('Tick')%32!=j:
   ck(not(g('DoorOpen',j) and 32<=g('GirlY')<=56 and abs(g('GirlX')-(96*j))<3),f'door_lock_no_spawn_{j}',phase)
  c=cache.get((j,g('Base',j),g('Length',j)));ck(c is not None,f'rank_path_length_{j}')
  if c is not None:ck(c==(g('Limit',j),g('Partial',j)),f'rank_cache_{j}')
  ck(1<=g('Timer',j)<=84,f'rank_timer_{j}');ck(g('InnerDamage',j)<=2 and g('SectionDamage',j) in (0,16),f'rank_damage_{j}')
 return hard,phase,hist,unknown

def classify(raw,prov,metrics,mode,id,prior=None):
 r=bytes.fromhex(raw) if isinstance(raw,str) else bytes(raw);h,p,t,u=flags(r)
 if 'not_initialized_live' in u:cl='HISTORY_OR_PHASE_INSUFFICIENT'
 elif h:cl='EXCLUDED_ABSOLUTE'
 elif p:cl='EXCLUDED_AT_FRAME_PHASE'
 elif t:cl='HISTORY_CONDITIONAL'
 else:cl='COMPATIBLE_NOT_PROVEN'
 if prov=='natural_native':cl='OBSERVED_NATURAL' if not (h or p or t) else 'NATURAL_PREDICATE_CONFLICT'
 return dict(id=id,mode=mode,provenance=prov,raw=r.hex(),sha256=sha(r),classification=cl,absolute=h,phase=p,conditional=t,unknown=u,metrics=metrics,previous_flags=prior)

def summarize(rows):
 c=collections.Counter(x['classification'] for x in rows);over=[x for x in rows if x['metrics']['vblank']>2600 or x['metrics'].get('overscan',0)>2150 or x['metrics'].get('lines',262)!=262 or x['metrics'].get('bit7',False)]
 return dict(count=len(rows),classes=dict(c),bad=len(over),bad_classes=dict(collections.Counter(x['classification'] for x in over)),max_vblank=max(x['metrics']['vblank'] for x in rows),max_overscan=max(x['metrics'].get('overscan',0) for x in rows),absolute_flags=dict(collections.Counter(k for x in rows for k in x['absolute'])),phase_flags=dict(collections.Counter(k for x in rows for k in x['phase'])),conditional_flags=dict(collections.Counter(k for x in rows for k in x['conditional'])))
# Use archived actual TI native records rather than interpreting them as a new campaign.
def rows(path):
 op=gzip.open if str(path).endswith('.gz') else open;prev=None;poll=[];read={};joy=[];sw=[];res=[]
 with op(path,'rt') as f:
  for l in f:
   q=l.strip(',\n').split(',');k=q[0]
   if k=='H5_FIXTURE_READBACK':read[int(q[1])]=bytes.fromhex(q[2])
   elif k=='HEALTH_TIMINT':poll.append(list(map(int,q[1:5])))
   elif k=='H5_RIOT_INPUT':(joy if q[2]=='640' else sw).append(int(q[3]))
   elif k=='CABIN_FRAME':
    n=int(q[1]);r=bytes.fromhex(q[3]);res.append(dict(frame=n,lines=int(q[2]),pre=(read[n]+prev[117:] if n in read and prev else prev),post=r,poll=poll,joy=joy,sw=sw,fixture=n in read));prev=r;poll=[];joy=[];sw=[]
 return res

if __name__=='__main__':
 # Read exact prior rows, retain original flags and old negative results.
 diag=[]
 for m in ('normal','expert'):
  for q in readj(I/'review'/f'{m}_0_1176.json'):
   old={k:q[k] for k in ('speed_bad','door_history_bad','soundA_bad','soundB_live_bound_bad','any_flag')};row=classify(q['raw'],'injected_old_campaign',q['variants']['TI_frozen'],m,q['index'],old);row['anchor']=q['anchor'];row['pair']=q['pair'];row['q_vblank']=q['variants']['Q']['vblank'];diag.append(row)
 save('classifications2352.json',diag)
 natural=[];anchors=[];control=[]
 for m in ('normal','expert'):
  path=A/'native'/f'natural_{m}_TI';assert (path/'loaded.bin').read_bytes()==rom and (path/'complete.marker').exists();r=rows(path/'tia.log');assert len(r)==1800 and not any(x['fixture'] for x in r)
  for q in r[3:]:
   if len(q['poll'])!=2:continue
   met=dict(vblank=q['poll'][0][1],overscan=q['poll'][1][1],bit7=bool((q['poll'][0][3]|q['poll'][1][3])&128),lines=q['lines'])
   if get(q['pre'],'InitFlag')==1 and get(q['pre'],'Dead')==0:
    z=classify(q['pre'],'natural_native',met,m,q['frame']);natural.append(z);anchors.append((m,q,met))
   else:control.append(dict(mode=m,frame=q['frame'],metrics=met,pre=q['pre'].hex()))
 save('natural_live.json',natural);save('natural_other_phase.json',control)
 # Old exact 57 anchors: archived prior OPT II raw, TI actual metrics from corrective report/model.
 old=[]
 for q in readj(I/'review/old.json'):
  m,lane,n=q['mode'],q['lane'],q['frame'];p=I/'takeover/native'/f'combined_{lane}_{m}'/'tia.log.gz';key=(m,lane)
  if 'old_cache' not in globals():old_cache={}
  if key not in old_cache:old_cache[key]={x['frame']:x for x in rows(p)}
  x=old_cache[key][n];z=classify(x['pre'],'injected_or_descended_from_injection',q['variants']['TI_frozen'],m,f'{lane}:{n}');z['fixture_at_target']=x['fixture'];old.append(z)
 save('old57.json',old)
 loc=[];rr=readj(I/'review/local36.json');rawlocal=readj(I/'core/health/closure/audit/local_rr3.json');assert len(rr)==len(rawlocal)==36
 for j,(q,r) in enumerate(zip(rr,rawlocal)):
  assert (q['i'],q['mode'],q['mon'])==(r['i'],r['mode'],r['mon']);a=classify(r['pre'],'injected_local_predecessor',q['results']['TI_frozen'][0],q['mode'],f'{j}:pre');b=classify(r['succ'],'archived_model_successor_protected_RAM_matched_TI',q['results']['TI_frozen'][1],q['mode'],f'{j}:succ');b['ancestor_classification']=a['classification'];loc.extend([a,b])
 save('local36.json',loc)
 summary={'diagnostic':summarize(diag),'old57':summarize(old),'local36_pre':summarize(loc[::2]),'local36_succ':summarize(loc[1::2]),'natural_live':summarize(natural),'natural_other_phase':{'count':len(control),'max_vblank':max((x['metrics']['vblank'] for x in control),default=None),'max_os':max((x['metrics']['overscan'] for x in control),default=None),'bad':sum(x['metrics']['vblank']>2600 or x['metrics']['overscan']>2150 or x['metrics']['bit7'] or x['metrics']['lines']!=262 for x in control)},'cache_states':len(cache),'lfsr_states':len(seen),'soundA_values':sorted(sa),'soundB_live_max':sb_live}
 save('summary.json',summary);print(json.dumps(summary,indent=2),flush=True)
 # Explicit export of input/provenance for future bounded branch generator; only exact recorded starts.
 save('natural_anchor_receipts.json',[dict(mode=m,frame=q['frame'],raw=q['pre'].hex(),post=q['post'].hex(),joy=q['joy'][-1] if q['joy'] else 255,switch=q['sw'][-1] if q['sw'] else (127 if m=='expert' else 63),fire=get(q['post'],'Input'),metrics=met) for m,q,met in anchors])
