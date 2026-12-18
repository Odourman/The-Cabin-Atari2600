from pathlib import Path
import collections as C, gzip,json
D=Path('.')
def load(p):
 matches={}; inframe=[]; unexpected=[]; phase=None; events=0
 op=gzip.open if p.suffix=='.gz' else open
 with op(p,'rt') as f:
  for l in f:
   a=l.strip().split(',')
   if a[0]=='SAFE_HOLE':inframe.append((a[1],a[2],a[3],a[4],a[5],a[6],a[7]))
   elif a[0]=='SAFE_FORBIDDEN_READ':events+=1
   elif a[0]=='CABIN_FRAME':
    frame=int(a[1]);matches[frame]=(bytes.fromhex(a[3]),inframe);inframe=[]
 return matches,events
cases=json.loads(Path('../inputs/core/evidence/input-map.json').read_text())
summary=json.loads(Path('../evidence/native-audit.json').read_text())
count=C.Counter();diff=[]
for c in cases:
 n=c['name']; a,_=load(D/'scans3'/('new_'+n+'.csv'));b,_=load(D/'scans3'/('base_'+n+'.csv'))
 for i,(r,h) in a.items():
  if i<=10 or i not in b or r[0x41]>=72 or b[i][0][0x41]>=72:continue
  # Matched post-fixture live/death: same physical cycle, byte, slot, PC and guard kind even if old observer mislabels active code.
  if any(u!=v for k,(u,v) in enumerate(zip(r[:117],b[i][0][:117])) if k not in (0x4b,0x4c)):continue
  if h!=b[i][1]:diff.append([n,i,len(h),len(b[i][1]),h[:1],b[i][1][:1]])
  count['matched_frames']+=1;count['legacy_identical_flags']+=len(h) if h==b[i][1] else 0
assert not diff,diff[:20]
p=D/'runs/REBAL_ui_X11/tia.log.gz'
x,ev=load(p)
# Bank 2 title path reads intentionally occupied bytes in old broad H5 hole.
# An opcode/prefetch must be in title code; data read addresses restricted to
# the precise title display tables. Historical Durability reads are separate.
ranges=((0xf144,0xf153),(0xf3d1,0xf3fd),(0xf8ed,0xf8fb),(0xf9d7,0xf9ff),(0xfb43,0xfba2))
title_pcs=((0xf144,0xf153),(0xf8ed,0xf8fb),(0xf9d7,0xf9ff),(0xfb6f,0xfba2),(0xff3e,0xff51),(0xffbb,0xffbc))
unexpected=[]
for i,(r,h) in x.items():
 for cy,ad,val,bank,pc,ix,w in h:
  ad=int(ad,16);pc=int(pc,16)
  if bank=='2' and any(a<=ad<z for a,z in ranges):
   if (r[0x40]!=0x80 and (i-1 not in x or x[i-1][0][0x40]!=0x80)) or not(any(a<=pc<z for a,z in title_pcs) or 0xf9d7<=pc<0xfa00):
    unexpected.append([i,hex(ad),hex(pc),r[0x40]])
   else:count['intentional_title_only_reads']+=1
assert not unexpected,unexpected[:20]
count['ui_raw_old_guard_flags_including_known_legacy']=ev
Path('../evidence/guard.json').write_text(json.dumps(dict(count,unexpected=unexpected),indent=2));print(json.dumps(dict(count)))
