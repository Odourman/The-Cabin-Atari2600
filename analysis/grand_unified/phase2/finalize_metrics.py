from pathlib import Path
import gzip,json,collections,itertools,csv
D=Path(__file__).parent
# Actual access classification. All 13-bit normalized addresses retain original address and bank in raw logs.
base=(D/'reference/fullgame/build/TheCabin_NTSC_F6.bin').read_bytes()
result={}
for run in ('resumed_camper','resumed_directed'):
 counts=collections.Counter();sites=collections.Counter();unexpected=[];oldpage=[];rts=[]
 for l in gzip.open(D/'runs'/run/'tia.log.gz','rt'):
  if not l.startswith('P2_BUS_R,'):continue
  q=l.strip().split(',');cyc,start,b=int(q[1]),int(q[2]),int(q[3]);pc,addr=int(q[4],16),int(q[5],16);addr&=8191;offset=cyc-start;x=int(q[9]);op=base[b*4096+(pc&4095)] if pc>=0xf000 else -1
  if 0x1ff6<=addr<=0x1ff9:kind='hotspot'
  elif b==1 and 0x1500<=addr<=0x153b:
   assert pc in (0xf085,0xf0ae) and op==0xbd and offset==4 and 46<=x<=105 and addr==0x1500+(x-46),q
   kind='indexed_discard';oldpage.append(q)
  elif b==3 and addr==0x1f6e:
   assert pc==0xff6d and op==0x60 and offset==2,q
   kind='RTS_discard';rts.append(q)
  elif b==3 and 0x13f5<=addr<0x13fc:kind='cooldown_active_code_or_operand'
  else:kind='unclassified';unexpected.append(q)
  counts[kind]+=1;sites[(kind,b,f'{pc:04X}')]+=1
 result[run]={'counts':dict(counts),'sites':[[*k,v] for k,v in sorted(sites.items())],'unclassified':unexpected,'indexed_discard':oldpage,'rts_discard':rts}
(D/'bus_classification.json').write_text(json.dumps(result,indent=2));print({k:v['counts'] for k,v in result.items()})
def frames(p):
 tia=[];poll=[]
 for l in gzip.open(p/'tia.log.gz','rb'):
  if l.startswith(b'VERIFY_TIA_UPDATED,'):tia.append(tuple(map(int,l.split(b',')[1:])))
  elif l.startswith(b'HEALTH_TIMINT,'):poll.append(tuple(map(int,l.split(b',')[1:])))
  elif l.startswith(b'CABIN_FRAME,'):
   yield int(l.split(b',')[1]),tia,poll;tia=[];poll=[]
   if int(l.split(b',')[1])==1803:return
out={}
for lane,ref in [('camper','resumed_camper'),('expert','base_expert')]:
 for variant in ('fast','neutral'):
  changed=[];deltas=collections.Counter();regs=collections.Counter();pollchanges=[];first=[]
  for a,b in zip(frames(D/'runs'/ref),frames(D/'runs'/f'cool_{variant}_{lane}')):
   assert a[0]==b[0]; i=a[0]
   if a[1]!=b[1]:
    changed.append(i)
    for x,y in itertools.zip_longest(a[1],b[1]):
     if x!=y and x and y:
      if x[0]==y[0]:deltas[y[2]-x[2]]+=1;regs[x[0]]+=1
      if len(first)<12:first.append([i,x,y])
   if a[2]!=b[2]:pollchanges.append([i,a[2],b[2]])
  out[f'{lane}_{variant}']={'changed_frames':changed,'n':len(changed),'delta_cycles':dict(deltas),'registers':dict(regs),'poll_changes':pollchanges,'first':first}
(D/'cool_tia_audit.json').write_text(json.dumps(out,indent=2));print({k:(v['n'],len(v['poll_changes']),v['delta_cycles']) for k,v in out.items()})
