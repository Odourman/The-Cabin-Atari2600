import json,gzip,struct,model as m,collections
D=m.D;V=D.parent/'ver';out=[]
for tag in ('pred2','rr3'):
 for mode in ('normal','expert'):
  p=V/'runs'/f'closure_{tag}_{mode}';r={};prev=None;poll=[];joy=[];sw=[];fi={};stack=[]
  for l in gzip.open(p/'tia.log.gz','rt'):
   q=l.strip().split(',');k=q[0]
   if k=='H5_FIXTURE_READBACK':fi[int(q[1])]=bytes.fromhex(q[2])
   elif k=='HEALTH_TIMINT':poll.append(list(map(int,q[1:5])))
   elif k=='H5_RIOT_INPUT':(joy if q[2]=='640' else sw).append(int(q[3]))
   elif k=='SAFE_STACK':stack.append(int(q[2]))
   elif k=='CABIN_FRAME':
    n=int(q[1]);b=bytes.fromhex(q[3]);r[n]=dict(n=n,pre=(fi[n]+prev[117:] if n in fi else prev),post=b,poll=poll,joy=joy,sw=sw,lines=int(q[2]),stack=255-min(stack,default=255));prev=b;poll=[];joy=[];sw=[];stack=[]
  assert list(fi)==[11] and (p/'loaded.bin').read_bytes()==m.ROM and len(r)==60
  f=[]
  with gzip.open(p/'native-frames.gz','rb') as g:
   assert g.read(4)==struct.pack('<I',51200)
   while h:=g.read(24):f.append(struct.unpack('<QQQ',h));assert len(g.read(51200))==51200
  times={n:cy for n,cy,sm in f};
  for n in (11,12):
   q=r[n];c=m.CPU();c.trace_enabled=True;pred=c.full(q['pre'],q['joy'][-1],q['sw'][-1],q['post'][110]);diff=[i+128 for i,(a,b) in enumerate(zip(c.mem[128:256],q['post'])) if a!=b];assert list(pred[:2])==[z[1] for z in q['poll']] and not diff,(tag,mode,n,pred,q['poll'],diff)
   rec={k:(v.hex() if isinstance(v,bytes) else v) for k,v in q.items()};rec.update(tag=tag,mode=mode,model=pred,frame_period=times[n+1]-times[n],next_lines=r[n+1]['lines'],injected=n in fi,diff=diff);out.append(rec)
   print(tag,mode,n,'polls',rec['poll'],'frameperiod',rec['frame_period'],'MonDir',q['pre'][16],q['post'][16],'cuts',q['pre'][24],q['post'][24], 'stack',q['stack'], 'model',pred)
   if tag=='rr3' and mode=='normal' and n==12:
    # derive routine spans and WSYNC waits from exact candidate instruction model, using actual input and pre-state.
    starts={};ends=[];ws=[];frames=[];timer=None;trace=c.trace
    for i,(b,pc,op,t,*reg) in enumerate(trace):
     if b==0 and pc==m.S[0]['WaitBlank']:end=t;break
     if op in (0x8d,0x85):
      raw=m.ROM[b*4096+(pc&4095):b*4096+(pc&4095)+3];a=int.from_bytes(raw[1:3] if op==0x8d else raw[1:2],'little');cost=4 if op==0x8d else 3
      if a==0x296:timer=t+cost
      if a==2 and timer is not None:ws.append((t+cost-timer,trace[i+1][3]-timer))
     for bank,name in ((3,'SelectRender'),(3,'FireSampled'),(3,'AttackVine'),(3,'CLAttackRect'),(1,'RectService'),(1,'Cut'),(1,'ChooseAlternate'),(1,'SyncTip'),(0,'Position'),(0,'AfterLogic')):
      if b==bank and pc==m.S[bank].get(name):starts.setdefault(name,[]).append(t)
    # exact actual subroutine timings inclusive RTS, trace nesting by JSR/RTS.
    timings={};stack=[]
    for i,(b,pc,op,t,*reg) in enumerate(trace):
     if b==0 and pc==m.S[0]['WaitBlank']:break
     if op==0x20:
      target=trace[i+1];names=[name for name in ('ChooseAlternate','SyncTip','RectService','Position','CLAttackRect','CLAxePrepared','FireSampled','Contact') if m.S[target[0]].get(name)==target[1]];stack.append((names,t))
     elif op==0x60 and stack:
      ns,t0=stack.pop()
      for name in ns:timings.setdefault(name,[]).append(trace[i+1][3]-t0)
    res=dict(vb=pred[0],timer=timer,poll=end+4,wsync=ws,work=pred[0]-sum(b-a for a,b in ws),starts={k:[a-timer for a in v] for k,v in starts.items()},call_cycles=timings)
    (D/'rr3_path_timing.json').write_text(json.dumps(res,indent=2));(D/'rr3_trace.json').write_text(json.dumps(trace));print(res)
(D/'predecessor_native.json').write_text(json.dumps(out,indent=2))
