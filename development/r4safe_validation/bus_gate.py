#!/usr/bin/env python3
"""RR1/SAFE sealed replay checker. Observed states, real frame bytes and PCM;
full instruction-bounded bus exception. No general DISASM_NONE waiver."""
import argparse,copy,collections,gzip,hashlib,json,struct,sys,zipfile,io
from pathlib import Path
if not __debug__:raise RuntimeError('assertions mandatory')
H={'original':'e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8','candidate':'3b1e73ce2704b161fb31c471b32afac94b8368fcdf5452a852dbcb320b31a033'}
sha=lambda b:hashlib.sha256(b).hexdigest()
def state(row):
 assert row[0] in ('RR_S','RR_E') and len(row)==9
 return (int(row[1]),*(int(x,16) for x in row[2:8]),int(row[8]))
def read(row):
 assert row[0]=='RR_R' and len(row)==9
 return (int(row[1]),int(row[2],16),int(row[3],16),int(row[4]),int(row[5]),int(row[6]),int(row[7],16),int(row[8],16))
def hole(bank,addr):return (addr&0x1000)!=0 and ((bank==1 and 0x43c<=(addr&0xfff)<=0x53b) or (bank==2 and 0x023<=(addr&0xfff)<=0xba2))
def qualify(groups,rom):
 assert len(groups)==2
 ld,cmp=groups;pre=ld['pre'];post=ld['post'];pc=pre[1];x=pre[3]
 assert pc in ((0xf07d,0xf09e) if rom[0x107d:0x1082]==bytes.fromhex("bdd2f5c5a7") else (0xf085,0xf0ae)) and 0<=x<150 and pre[-1]==1
 assert rom[0x1000+(pc&0xfff):0x1000+(pc&0xfff)+5]==b'\xbd\xd2\xf5\xc5\xa7'
 base=0xf5d2;eff=base+x;cross=(base&255)+x>255;ghost=(base&0xff00)|(eff&255)
 addrs=[pc,pc+1,pc+2]+([ghost] if cross else [])+[eff]
 assert ld['op']==0xbd and [q[1] for q in ld['reads']]==addrs
 assert [q[0] for q in ld['reads']]==list(range(pre[0]+1,pre[0]+1+len(addrs)))
 assert post[0]-pre[0]==len(addrs) and post[1]==pc+3
 assert all(q[3]==q[4]==1 and q[2]==rom[0x1000+(q[1]&0xfff)] and q[7]==q[2] for q in ld['reads'])
 assert [q[5] for q in ld['reads']]==[2048,2048,2048]+([0] if cross else [])+[8]
 assert all(a[7]==b[6] for a,b in zip(ld['reads'],ld['reads'][1:]))
 v=rom[0x1000+(eff&0xfff)]
 assert post[2]==v and post[3:5]==pre[3:5] and post[6:]==pre[6:]
 assert post[5]==((pre[5]&~0x82)|(0x80 if v&128 else 0)|(2 if v==0 else 0))
 assert cmp['pre']==post and cmp['op']==0xc5 and [q[1] for q in cmp['reads']]==[pc+3,pc+4,0xa7]
 assert cmp['post'][0]-cmp['pre'][0]==3 and cmp['post'][1]==pc+5
 assert [q[0] for q in cmp['reads']]==list(range(post[0]+1,post[0]+4))
 assert [q[5] for q in cmp['reads']]==[2048,2048,8]
 assert all(q[3]==q[4]==1 and q[7]==q[2] for q in cmp['reads'])
 assert cmp['reads'][0][6]==v and cmp['reads'][0][2]==0xc5 and cmp['reads'][1][2]==0xa7
 assert all(a[7]==b[6] for a,b in zip(cmp['reads'],cmp['reads'][1:]))
 assert cmp['post'][2]==v and cmp['post'][3:5]==pre[3:5] and cmp['post'][6:]==pre[6:]
 data=cmp['reads'][-1][2];res=(v-data)&255
 assert cmp['post'][5]==((post[5]&~0x83)|(0x80 if res&128 else 0)|(2 if res==0 else 0)|(1 if v>=data else 0))
 norm=[];qualified=[]
 for q in ld['reads']:
  if hole(q[3],q[1]):
   assert cross and q[1]==ghost and q[5]==0 and 46<=x<=105 and ghost==0xf500+x-46
   assert (ghost&0x1fff) not in range(0x1ff0,0x1ffa) and (eff&0x1fff) not in range(0x1ff0,0x1ffa)
   qualified.append(q);norm.append(q[:2]+(0,)+q[3:7]+(0,));continue
  if cross and q[1]==eff and 46<=x<=105:q=q[:6]+(0,)+q[7:]
  norm.append(q)
 assert all(not hole(q[3],q[1]) for q in cmp['reads'])
 assert len(qualified)==int(cross and 46<=x<=105)
 return dict(pc=pc,x=x,pre=pre,post=post,cmp_post=cmp['post'],cycles=len(addrs),hole=qualified,raw=ld['reads']+cmp['reads'],normalized=norm+cmp['reads'])
def controls(group,rom):
 assert qualify(group,rom)['hole']
 out={'positive':True}
 def reject(name,mutate):
  g=copy.deepcopy(group);mutate(g)
  try:qualify(g,rom)
  except (AssertionError,ValueError,TypeError,IndexError):out[name]=True
  else:raise AssertionError(('negative control accepted',name))
 def field(g,i,j,v):r=list(g[0]['reads'][i]);r[j]=v;g[0]['reads'][i]=tuple(r)
 reject('unknown_type',lambda g:field(g,3,5,7));reject('opcode_fetch',lambda g:field(g,3,5,2048));reject('functional_data',lambda g:field(g,3,5,8));reject('wrong_bank',lambda g:field(g,3,3,2));reject('switch_bank',lambda g:field(g,3,4,0));reject('wrong_cycle',lambda g:field(g,3,0,g[0]['reads'][3][0]+1));reject('wrong_address',lambda g:field(g,3,1,g[0]['reads'][3][1]+1));reject('bad_effective',lambda g:field(g,4,2,g[0]['reads'][4][2]^1));reject('missing_effective',lambda g:g[0]['reads'].pop());reject('missing_cmp',lambda g:g.pop());reject('extra_read',lambda g:g[0]['reads'].insert(4,g[0]['reads'][3]));reject('wrong_op',lambda g:g[0].__setitem__('op',0xb9));reject('wrong_following_opcode',lambda g:g[1].__setitem__('op',0xea));reject('wrong_final_a',lambda g:g[0].__setitem__('post',g[0]['post'][:2]+(g[0]['post'][2]^1,)+g[0]['post'][3:]));return out

