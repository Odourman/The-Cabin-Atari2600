#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys
E=Path(sys.argv[1])
if not __debug__:raise RuntimeError('assertions required')
expected={'G6':'e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796','RR1':'55c27a232e360de1e398155a4df8f60d42d7a614ce4be3f6c3dc16935ab3bb3b'}
def state(row):
 assert row[0] in ('RR_S','RR_E')
 return (int(row[1]),*(int(x,16) for x in row[2:8]),int(row[8]))
def read(row):
 assert row[0]=='RR_R'
 return (int(row[1]),int(row[2],16),int(row[3],16),int(row[4]),int(row[5]),int(row[6]),int(row[7],16),int(row[8],16))
def qualify(case,rom,pc,x):
 # Two exact instructions, no intervening host/device read or write.
 groups=[];g=None
 for row in case:
  if row[0]=='RR_S':
   assert g is None;g={'pre':state(row),'reads':[],'op':None}
  elif row[0]=='RR_OP':
   assert g is not None and g['op'] is None;g['op']=int(row[1],16)
  elif row[0]=='RR_R':
   assert g is not None;g['reads'].append(read(row))
  elif row[0]=='RR_W':raise AssertionError('unexpected write')
  elif row[0]=='RR_E':
   assert g is not None;g['post']=state(row);groups.append(g);g=None
 assert g is None and len(groups)==2
 ld,cmp=groups;pre=ld['pre'];post=ld['post']
 assert pre[1:]==(pc,0xa5,x,0x5a,0x65,0xfd,1)
 base=0xf5d2;eff=base+x;cross=(base&255)+x>255;ghost=(base&0xff00)|(eff&255)
 addrs=[pc,pc+1,pc+2]+([ghost] if cross else [])+[eff]
 assert ld['op']==0xbd and [q[1] for q in ld['reads']]==addrs
 assert [q[0] for q in ld['reads']]==list(range(pre[0]+1,pre[0]+1+len(addrs)))
 assert post[0]-pre[0]==len(addrs) and post[1]==pc+3
 assert all(q[3]==q[4]==1 and q[2]==rom[0x1000+(q[1]&0xfff)] and q[7]==q[2] for q in ld['reads'])
 v=rom[0x1000+(eff&0xfff)]
 assert post[2]==v and post[3:5]==pre[3:5] and post[6:]==pre[6:]
 assert post[5]==((pre[5]&~0x82)|(0x80 if v&128 else 0)|(2 if v==0 else 0))
 assert cmp['pre']==post and cmp['op']==0xc5 and [q[1] for q in cmp['reads']]==[pc+3,pc+4,0xa7]
 assert cmp['post'][0]-cmp['pre'][0]==3
 assert [q[0] for q in cmp['reads']]==list(range(post[0]+1,post[0]+4))
 assert cmp['reads'][0][6]==v and cmp['reads'][0][7]==0xc5
 assert cmp['post'][2]==v and cmp['post'][3:5]==pre[3:5] and cmp['post'][6:]==pre[6:]
 # Only precise qualified ghost may differ; old bus of following final read
 # is the same discarded byte, overwritten by identical effective result.
 norm=[]
 for q in ld['reads']:
  if cross and q[1]==ghost:
   assert q[5]==0 and q[1] not in range(0xfff6,0xfffa)
   if 0xf43c<=q[1]<=0xf53b:
    assert 46<=x<=105 and ghost==0xf500+x-46
    norm.append(q[:2]+(0,)+q[3:7]+(0,));continue
  if cross and q[1]==eff and 46<=x<=105:
   q=q[:6]+(0,)+q[7:]
  norm.append(q)
 return {'pc':pc,'x':x,'cycles':len(addrs),'ghost':ghost if cross else None,'hole':cross and 46<=x<=105,'result':v,'raw':ld['reads']+cmp['reads'],'normalized':norm+cmp['reads'],'post':post,'cmp_post':cmp['post']}
def arm(name):
 d=E/name;rom=(d/'loaded.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==expected[name]
 cases=[];current=None
 for line in (d/'probe.log').open():
  row=line.strip().split(',')
  if row[0]=='RR_CASE':
   if current is not None:cases.append(current)
   current=[row]
  elif row[0]=='RR_PROBE_DONE':
   assert current is not None;cases.append(current);current=None;break
  elif current is not None and row[0] in ('RR_S','RR_E','RR_OP','RR_R','RR_W'):current.append(row)
 assert len(cases)==300 and current is None
 out=[]
 for i,case in enumerate(cases):
  q=case[0];pc=0xf085 if i<150 else 0xf0ae;x=i%150
  assert [int(q[1]),int(q[2],16),int(q[3])]==[i,pc,x]
  out.append(qualify(case[1:],rom,pc,x))
 return out
a,b=arm('G6'),arm('RR1')
for x,y in zip(a,b):
 assert x['normalized']==y['normalized'] and x['post']==y['post'] and x['cmp_post']==y['cmp_post']
 assert x['raw']==y['raw'] or x['hole']
r={'cases_per_arm':len(a),'crossing_per_arm':sum(x['ghost'] is not None for x in a),'hole_reads_per_arm':sum(x['hole'] for x in a),'raw_different_cases':sum(x['raw']!=y['raw'] for x,y in zip(a,b)),'behavior_match':True,'absolute_no_read':'FAIL','synthetic_not_natural':True}
(E/'probe-result.json').write_text(json.dumps(r,indent=2));(E/'full-index-traces.json').write_text(json.dumps({'G6':a,'RR1':b},indent=2));print('RR_PROBE_RESULT',json.dumps(r))
