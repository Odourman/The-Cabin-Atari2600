"""Exact frozen code plus hypothetical single-door control-flow costs. No patch."""
import profile as p,json,random,collections
m=p.m;D=p.D;s=m.S[3]
pr=json.load(open(D/'results/profiles.json'));raw=bytearray.fromhex(pr['normal_11']['pre']);rnd=random.Random(31035)
def cal(r):
 c=m.CPU();c.prepare(bytes(r));old=c.call('CLDoorFast',0,0,0,3)+6
 x=r[s['GirlX']-128];y=r[s['GirlY']-128];sel=0 if x<3 else 1 if x>=94 else None
 if sel is None:return old,23,c
 gate=17 if sel==0 else 21;select=7 if sel==0 else 8
 if not r[s['DoorOpen']+sel-128]:return old,gate+select+7+8,c
 if y<32:return old,gate+select+6+3+2+3+8,c
 if y>=57:return old,gate+select+6+3+2+2+2+3+8,c
 # use exact original PlaySfx for actual register and sound length path
 f=m.CPU();f.prepare(bytes(r));sound=f.call('PlaySfx',sel,0,4,3)+6
 cost=gate+select+17+2+4+2+sound+4
 if r[s['HP']+sel-128]:cost+=3+8
 else:cost+=2+4+2+2+(3 if r[s['DoorTimer']+sel-128]<=233 else 4)+4+8
 return old,cost,c
hist=collections.Counter();maxcase=None;mincase=None
for i in range(4096):
 r=bytearray(raw);r[s['GirlX']-128]=rnd.choice([0,1,2,3,93,94,95,96,rnd.randrange(97)]);r[s['GirlY']-128]=rnd.choice([0,31,32,33,56,57,88,rnd.randrange(89)])
 for n in ('DoorOpen','HP','DoorTimer'):
  for o in range(2):r[s[n]+o-128]=rnd.randrange(2 if n=='DoorOpen' else 6 if n=='HP' else 256)
 r[s['SndA']-128]=rnd.randrange(256);r[s['SndB']-128]=rnd.randrange(256)
 old,new,_=cal(r);save=old-new;hist[save]+=1;z=dict(old=old,new=new,save=save,ram=r.hex())
 if maxcase is None or new>maxcase['new']:maxcase=z
 if mincase is None or save<mincase['save']:mincase=z
# exact sound effect 4 path cost range, all SndA bytes (SndB not consulted for this effect).
sc=[]
for a in range(256):
 r=bytearray(raw);r[s['SndA']-128]=a;c=m.CPU();c.prepare(bytes(r));sc.append(c.call('PlaySfx',0,0,4,3)+6)
w={}
for k,v in pr.items():
 c=next(z for z in v['calls'] if z['target_name']=='CLDoorFast');r=bytes.fromhex(next(z for z in v['entries'] if z['name']=='CLDoorFast')['ram']);old,new,_=cal(r);assert old==c['inclusive'];w[k]=dict(old=old,new=new,save=old-new)
res=dict(cases=4096,hist=dict(sorted(hist.items())),max_new=maxcase,least_saving=mincase,sound_cost_range=[min(sc),max(sc)],witnesses=w,estimated_old_door_touch_bytes=61,estimated_new_door_touch_bytes=48,conditional_door_worst=max(17+7,21+8)+17+8+max(sc)+4+2+4+2+2+4+4+8,notes='Keep original CLDoorFast entry and fast interior path, one chosen slot on edge. Hypothetical costs with same-page branches; no assembler or ROM written. Return X=FF on edge; A/C/V need final caller-liveness check. D projection retains earlier conservative 112 for all hot witnesses.')
(D/'results/door_cost.json').write_text(json.dumps(res,indent=2));print('range',min(hist),max(hist),'max',maxcase['new'],'sound',res['sound_cost_range'],'conditional max',res['conditional_door_worst'],'witness',w)
