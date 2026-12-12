import json,model as m,collections
D=m.D; q=json.load(open(D/'local_reach.json'))[2];orig=bytearray.fromhex(json.load(open(D/'targeted_results.json'))['selected'][1]['raw']);orig[79:81]=bytes([223,223]);succ=bytes.fromhex(q['succ']);
for tag,raw in [('direct',orig),('successor',succ)]:
 c=m.CPU();c.trace_enabled=True;c.full(raw,255,63,12);v=[]
 for b,p,o,t,*z in c.trace:
  if b==0 and p==m.S[0]['WaitBlank']:end=t;break
  v.append((b,p,o,t,z))
 print(tag,c.vb,'trace',len(v),'end',end);(D/f'{tag}_trace.json').write_text(json.dumps(v));
 print('calls',[(k,n) for k,n in c.profile.items() if k[0]==0 and k[1] in (m.S[0]['Position'],)][:10] if 'Position' in m.S[0] else '')
a=json.load(open(D/'direct_trace.json'));b=json.load(open(D/'successor_trace.json'))
for i,(x,y) in enumerate(zip(a,b)):
 if x[:3]!=y[:3]: print('first divergence',i,x,y,'labels',[(k,hex(v)) for k,v in m.S[x[0]].items() if abs(v-x[1])<10]);break
