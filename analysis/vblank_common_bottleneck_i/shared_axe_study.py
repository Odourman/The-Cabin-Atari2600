"""Read-only table algebra, exact shortest common superstring and conditional layout.
Does not write assembler, executable instruction bytes or ROM. Timing is hypothetical.
"""
import profile as p,json,itertools,functools,collections,math
D=p.D;m=p.m;s=m.S[3]
def R(n,i=0): return m.ROM[3*4096+(s[n]&4095)+i]
rows=[bytes(R('CLAData0' if r<9 else 'CLAData1',R('CLARowOff',r)+d) for d in range(26)) for r in range(15)]
k=min(k for k in range(26) if len({r[k:] for r in rows})==1); assert k==11
prefix=[r[:k] for r in rows];tail=rows[0][k:];assert len(set(prefix))==15
# Optimal superstring restricted to prefixes of equal length, via Hamiltonian path DP.
n=len(prefix);over=[[max(a for a in range(k+1) if prefix[i][k-a:]==prefix[j][:a]) for j in range(n)] for i in range(n)]
@functools.lru_cache(None)
def dp(mask,last):
 if mask==(1<<last):return k
 return min(dp(mask^(1<<last),i)+k-over[i][last] for i in range(n) if i!=last and mask&(1<<i))
mask=(1<<n)-1;last=min(range(n),key=lambda j:dp(mask,j));best=dp(mask,last);order=[last]
while mask!=(1<<last):
 prev=mask^(1<<last);i=min((i for i in range(n) if prev&(1<<i)),key=lambda i:dp(prev,i)+k-over[i][last]);assert dp(mask,last)==dp(prev,i)+k-over[i][last];mask=prev;last=i;order.append(last)
order.reverse();packed=prefix[order[0]]
for i,j in zip(order,order[1:]):packed+=prefix[j][over[i][j]:]
assert len(packed)==best
starts=[packed.index(r) for r in prefix];assert max(starts)+k<=256
classes=[starts[R('CLARowSel',i)] for i in range(30)]
# Proposed fixed layout with A+ (21 B), I (-7 B code), T (34 vs 35 B code).
# T replaces row-id + row-offset pair with one absolute,Y load of a 30-byte class/phase offset map.
# Old labels below FC3B shifted only inside CLAxePrepared, downstream FEA5 is kept fixed.
code_delta=21-7-1;phase=s['CLAPhase']+code_delta;ycl=phase+4;class_off=ycl+84;prefix_addr=0xfd00;tail_addr=prefix_addr+len(packed);dict_addr=tail_addr+len(tail);end=dict_addr+14
assert class_off==0xfce2 and class_off+30==prefix_addr and end<=s['CLDoorFast']
# Every indexed lookup stays in one CPU page, including biased tail base.
for start,size in [(phase,4),(ycl,84),(class_off,30),(prefix_addr,len(packed)),(tail_addr-k,26),(dict_addr,7),(dict_addr+7,7)]:assert start>>8==(start+size-1)>>8,(hex(start),size)
# Actual relative back branch, longest forward branch, and new early reject branches remain in range.
nextpc=s['CLANext']+code_delta;back=nextpc+3;assert -128<=s['CLAxeLoop']-back<=127
# Old earliest forward branch to Next is at FC10; all earlier branches target same Next.
assert 0<=nextpc-0xfc12<=127
# In A+ checks, dy<2 except special y; sum>=36. Old branch/lookup exact costs.
spans=[]
for i in range(7):
 v=R('CLADictLo',i)+256*R('CLADictHi',i);xs=[x for x in range(15) if v&(1<<x)];spans.append((min(xs,default=255),max(xs,default=0)))
# CLARun->CLAMask old: 44 (group0), 46+crosses (group1).
# New common suffix dispatch: 19c; prefix dispatch 45c, including jump.
# T moves TXA/PHA to entry, still one stack byte and same slot restored at CLAMask.
# Branch to common tail occurs before class lookup, no Y dependence on exit claimed.
def old_lookup(r,d):
 return 44 if r<9 else 46+int((s['CLARowOff']&255)+r>=256)+int((s['CLAData1']&255)+R('CLARowOff',r)+d>=256)
def tail_lookup(d):return 19 if d>=k else 45
def mask_old(u,h):return 2+3+2+(3+4 if u>=8 else 2+4+3)+4+2+4+2+(3 if h else 2)
def mask_new(i,u,h):return 2+4+3+(3 if u>spans[i][1] else 2+3+4)+4+2+(3 if h else 2)
H=collections.defaultdict(collections.Counter);hits=0
for y,ph,d,u in itertools.product(range(84),range(3),range(26),range(15)):
 c=R('CLAYClass',y)+ph;r=R('CLARowSel',c);i=rows[r][d]
 v=tail[d-k] if d>=k else packed[classes[c]+d];assert v==i
 hit=bool((R('CLADictLo',i)+256*R('CLADictHi',i))&(1<<u));assert hit==(spans[i][0]<=u<=spans[i][1]);hits+=hit
 # No upstream normalization cost changed by T or I; compare lookup+mask.
 t=old_lookup(r,d)-tail_lookup(d);q=mask_old(u,hit)-mask_new(i,u,hit)
 for name,x in [('T',t),('I',q),('TI',t+q)]:H[name][x]+=1
 # Cost on A+ pass cases including guard overhead; early rejected cases do not pay T/I.
 if not(d<2 and y not in (24,25)) and u+d<36:
  overhead=(5 if d>=2 else 13 if y==24 else 16)+12
  H['AplusTI_pass'][t+q-overhead]+=1
vout={};profs=json.load(open(D/'results/profiles.json'));opts=json.load(open(D/'results/options.json'))
for name,pr in profs.items():
 ins=pr['ins'];o=opts['witnesses'][name];details=[];saveT=0;saveTI=0;add=0
 for j in [j for j in ins if j['b']==3 and j['pc']==s['CLARun']]:
  b=bytes.fromhex(j['ram']);u=b[s['Ptr']-128];d=b[s['Ptr']+1-128];slot=j['regs'][1];y=b[s['MonsterY']+slot-128];ph=b[s['Candidate']-128];r=R('CLARowSel',R('CLAYClass',y)+ph);idx=rows[r][d];hit=spans[idx][0]<=u<=spans[idx][1]
  q=next(q for q in ins if q['b']==3 and q['pc']==s['CLAMask'] and q['t']>j['t']);assert q['t']-j['t']==old_lookup(r,d) and q['regs'][0]==idx
  t=old_lookup(r,d)-tail_lookup(d);i=mask_old(u,hit)-mask_new(idx,u,hit);saveT+=t;saveTI+=t+i;reject=(d<2 and y not in (24,25)) or u+d>=36
  if not reject:add+=t+i
  details.append(dict(row=r,y=y,phase=ph,dy=d,u=u,old_lookup=old_lookup(r,d),new_lookup=tail_lookup(d),T=t,I=i,Aplus_rejected=reject))
 def vb(x):return o['base']+76*math.ceil((o['arrival']-x-o['release'])/76)
 vout[name]=dict(T=saveT,TI=saveTI,AplusTI_increment=add,AplusTI_total=o['savings']['Aplus']+add,T_VB=vb(saveT),TI_VB=vb(saveTI),details=details)
res=dict(old_row_data=390,suffix_start=k,shared_suffix_bytes=len(tail),uncompressed_prefix_bytes=n*k,optimal_prefix_bytes=best,dp_states=dp.cache_info().currsize,dp_order=order,offsets=starts,packed_prefix=list(packed),tail=list(tail),class_phase_offsets=classes,domain=84*3*26*15,hit_bits=hits,cost_hist={k:dict(sorted(v.items())) for k,v in H.items()},witness=vout,layout={k:f'{v:04X}' for k,v in dict(phase=phase,yclass=ycl,class_phase_offset=class_off,prefix=prefix_addr,tail=tail_addr,dictionaries=dict_addr,exclusive_end=end,pinned_next=s['CLDoorFast'],next_slot=nextpc).items()},conditional_contiguous_bytes=s['CLDoorFast']-end,old_lookup_code_bytes=35,new_lookup_code_bytes=34,old_row_select_offset_bytes=45,new_row_select_offset_bytes=30,old_bit_table_bytes=15,additional_guard_code_bytes=21,backward_branch_offset=s['CLAxeLoop']-back,notes='Mathematical data and length/cost model only, no emitted assembler or ROM. Y differs; internal flags only as hit carry and restored slot. Exact caller and relocation/bus/TIA qualification required. DP exact within equal-length prefix superstring model, not global code optimality.')
(D/'results/shared_axe_study.json').write_text(json.dumps(res,indent=2));print('prefix',best,'states',dp.cache_info(),'layout',res['layout'],'contiguous',res['conditional_contiguous_bytes'],'back',res['backward_branch_offset']);print({k:(min(v),max(v),sum(n for x,n in v.items() if x<0)) for k,v in H.items()});print({k:{a:b for a,b in v.items() if a!='details'} for k,v in vout.items()})
