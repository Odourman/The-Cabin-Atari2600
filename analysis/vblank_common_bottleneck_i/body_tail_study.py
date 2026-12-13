"""Read-only bank1 alternative: shorten constant vector suffix, use exact body reject.
No assembler edits, emitted instruction bytes or modified ROM.
"""
import profile as p,json,itertools,collections,math
D=p.D;m=p.m;s=m.S[1];ss=m.S[3]
def R(n,i=0):return m.ROM[4096+(s[n]&4095)+i]
vecs=[bytes(R('CLVec'+str(i),j) for j in range(216)) for i in range(3)]
assert vecs[0][108:]==bytes([33])*108 and vecs[0][107]!=33
# Add 8 bytes to each of CLPose0 and H5CLPose0; only CLService additionally gets 9-byte early guard after STX Ptr+1.
# Retain fixed CLVec1/2, dict, CLBitMask and all post-vector entries. H5CL code still fits existing F4F4..F4FF pad.
shift=17;new={n:s[n]+shift for n in ('CLClassY','CLClassOff','CLMap0','CLMap1','CLVec0')};end=new['CLVec0']+108
assert end==0xfcf3 and s['CLVec1']==0xfd4e
assert 0xf4f4+8<=0xf500
opts=json.load(open(D/'results/options.json'));mins=opts['body_min'];assert len(mins)==15
hist=collections.defaultdict(collections.Counter);hits=0
for y,ctx,d,u in itertools.product(range(84),range(12),range(30),range(15)):
 cl=R('CLClassY',y);off=R('CLClassOff',cl)+d;name='CLMap0' if cl<8 else 'CLMap1';v=R(name,off);i=v+ctx%4;assert 0<=i<216
 orig=vecs[ctx//4][i];val=33 if ctx<4 and i>=108 else vecs[ctx//4][i];assert orig==val
 bit=bool((R('CLDictLo',orig)+256*R('CLDictHi',orig))&(1<<u));hits+=bit;reject=d<mins[u];assert not(bit and reject)
 # old/new indexed penalties at relocated map/class/offset loads. LDA CLVec0 prefix no cross.
 cross=lambda a,i:int((a&255)+i>=256)
 extra=sum(cross(new[t],j)-cross(s[t],j) for t,j in [('CLClassY',y),('CLClassOff',cl),(name,off)])
 if ctx<4:extra+=5-cross(s['CLVec0'],i)+ (cross(new['CLVec0'],i) if i<108 else 0)
 # Upper and lower lookup use same 15-byte table; reject skips all table dispatch, preserves Ptr+1 from STX.
 hist['U_extra'][extra]+=1
 if not reject:hist['B9U_pass_extra'][12+extra]+=1
out={};profs=json.load(open(D/'results/profiles.json'))
for key,v in profs.items():
 ins=v['ins'];o=opts['witnesses'][key];save=0;ds=[]
 for z in [a for a in ins if a['b']==1 and a['pc']==s['CLBRun']]:
  raw=bytes.fromhex(z['ram']);u=raw[s['Tmp']-128];d=raw[s['Tmp2']-128];ctx=raw[s['Ptr']-128];y=raw[s['MonsterY']+z['regs'][1]-128];cl=R('CLClassY',y);off=R('CLClassOff',cl)+d;name='CLMap0' if cl<8 else 'CLMap1';a=R(name,off);i=a+ctx%4
  nxt=next(a for a in ins if a['b']==1 and a['pc']==s['CLBodyNext'] and a['t']>z['t']);old=nxt['t']-z['t'];reject=d<mins[u];cross=lambda a,i:int((a&255)+i>=256)
  extra=sum(cross(new[t],j)-cross(s[t],j) for t,j in [('CLClassY',y),('CLClassOff',cl),(name,off)])
  if ctx<4:extra+=5-cross(s['CLVec0'],i)+(cross(new['CLVec0'],i) if i<108 else 0)
  sv=old-16 if reject else -12-extra # old STX Ptr+1=3 + guard13; pass original STX retained
  save+=sv;ds.append(dict(u=u,d=d,y=y,ctx=ctx,vec_index=i,reject=reject,old=old,guarded_saved=sv,compression_extra_if_lookup=extra))
 out[key]=dict(B9U=save,details=ds,VB=o['base']+76*math.ceil((o['arrival']-save-o['release'])/76))
res=dict(cases=84*12*30*15,hits=hits,old_tail_bytes=108,new_inline_bytes_main=17,new_inline_bytes_H5=8,spare_start=f'{end:04X}',spare_end=f'{s["CLVec1"]-1:04X}',spare_bytes=s['CLVec1']-end,new_tables={k:f'{v:04X}' for k,v in new.items()},cost_hist={k:dict(sorted(v.items())) for k,v in hist.items()},witnesses=out,notes='Both CL and H5 consumers must use the constant suffix guard; B9 only added to CL. H5 original reserved pad shrinks 12 to 4. Only mathematical placement and cost, no code written. U extra excludes B9. Conditional spare can house e.g. 15-byte min table and 51-byte safe-start table in FD00..FD41; 24-byte N table then not same-page packable. Branch, flags, old-page reads and all H5 overscan tests mandatory.')
(D/'results/body_tail_study.json').write_text(json.dumps(res,indent=2));print('layout',res['new_tables'],res['spare_start'],res['spare_end'],res['spare_bytes']);print('cost ranges',{k:(min(v),max(v)) for k,v in hist.items()});print({k:v['B9U'] for k,v in out.items()})
