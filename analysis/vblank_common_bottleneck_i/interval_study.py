"""Read-only interval dictionary alternative; no generated or modified ROM/source."""
import profile as p,json,itertools,math
D=p.D;m=p.m;S=m.S;s=S[3]
def R(b,n,i=0):return m.ROM[b*4096+(S[b][n]&4095)+i]
def table(b,l,h,n):
 out=[];bad=[]
 for i in range(n):
  v=R(b,l,i)+256*R(b,h,i); xs=[x for x in range(15) if v&(1<<x)]; lo=min(xs,default=255);hi=max(xs,default=0)
  if any(bool(v&(1<<x))!=(lo<=x<=hi) for x in range(15)):bad.append(i)
  out.append((lo,hi))
 return out,bad
spans,bad=table(3,'CLADictLo','CLADictHi',7);assert not bad
_,bodybad=table(1,'CLDictLo','CLDictHi',38);assert len(bodybad)==6
# Proposed dictionary selection: TAX; load upper[x]; compare normalized coordinate;
# if upper<coordinate go directly to common pop/restore; otherwise load coordinate
# and compare lower[x]; common PLA/TAX/BCS. Carry is exact, Y/other flags not asserted.
# No assembler text generated. Original ranges pinned for page timing; new branches same page.
def cost(i,u):
 lo,hi=spans[i];hit=lo<=u<=hi
 old=2+3+2+(3+4 if u>=8 else 2+4+3)+4+2+4+2+(3 if hit else 2)
 new=2+4+3+(3 if u>hi else 2+3+4)+4+2+(3 if hit else 2)
 return old-new,hit
checks=[]
for i,u in itertools.product(range(7),range(15)):
 save,h=cost(i,u);assert h==bool((R(3,'CLADictLo',i)+256*R(3,'CLADictHi',i))&(1<<u));checks.append(save)
vs=json.load(open(D/'results/profiles.json'));opts=json.load(open(D/'results/options.json'));out={}
for key,v in vs.items():
 ins=v['ins'];total=0;after=0;details=[]
 for i in [i for i in ins if i['b']==3 and i['pc']==s['CLAMask']]:
  r=bytes.fromhex(i['ram']);u=r[s['Ptr']-128];dy=r[s['Ptr']+1-128];slot=next(j['regs'][1] for j in ins if j['t']>i['t'] and j['b']==3 and j['pc']==0xfc74);y=r[s['MonsterY']+slot-128];idx=i['regs'][0];j=next(j for j in ins if j['t']>i['t'] and j['b']==3 and j['pc'] in (s['CLANext'],s['CLAHit']));saved,hit=cost(idx,u);assert not hit;assert j['t']-i['t']==cost(idx,u)[0]+(2+4+3+(3 if u>spans[idx][1] else 2+3+4)+4+2+2)
  total+=saved
  early=(dy<2 and y not in (24,25)) or (u+dy>=36)
  if not early:after+=saved
  details.append(dict(index=idx,u=u,dy=dy,y=y,save=saved,already_rejected_by_Aplus=early))
 a=opts['witnesses'][key];out[key]=dict(I=total,I_after_Aplus=after,details=details,VB=a['base']+76*math.ceil((a['arrival']-total-a['release'])/76))
res=dict(intervals=spans,body_noncontiguous=bodybad,exhaustive_dictionary_cases=len(checks),min_saving=min(checks),max_saving=max(checks),witness=out,estimated_code_bytes_old=24,estimated_code_bytes_new=17,conditional_dead_table_bytes=15,net_nominal_byte_reduction=22,placement='bank3 fixed existing dictionary addresses, local 7B and table 15B noncontiguous; no relocation or ABI proof; no additional RAM/stack; only hit carry and restored slot proven, Y and N/Z caller liveness required')
(D/'results/interval_study.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
