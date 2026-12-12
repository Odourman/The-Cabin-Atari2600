import json,model as m
D=m.D; rows=json.load(open(D/'local_reach.json'));out=[]
for q in rows:
 for mon in (0,1,2):
  b=bytearray.fromhex(q['pre']);b[16]=mon
  c=m.CPU();x=c.full(b,q['joy'],127 if q['mode']=='expert' else 63,12);succ=bytes(c.mem[128:256]);c2=m.CPU();y=c2.full(succ,q['joy'],127 if q['mode']=='expert' else 63,12);post=bytes(c2.mem[128:256]);rec=dict(q,mon=mon,pre=b.hex(),succ=succ.hex(),post=post.hex(),first=x,second=y,cut=(post[24]-succ[24])&255);out.append(rec)
  if y[0]>2600:print('OVER',q['i'],q['mode'],mon,x,y,'cut',rec['cut'],'dead',post[65])
(D/'local_rr3.json').write_text(json.dumps(out,indent=2))
for mode in ('normal','expert'):
 q=max((q for q in out if q['mode']==mode and q['cut']==1),key=lambda q:q['second'][0]);print('SELECT',mode,q['i'],q['mon'],q['second']);(D/f'rr3_{mode}.bin').write_bytes(bytes.fromhex(q['pre'])[:117]);(D/f'rr3_{mode}.tape').write_bytes(bytes([q['joy']>>4,1])*60)
