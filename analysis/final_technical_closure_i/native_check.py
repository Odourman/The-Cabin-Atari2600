import json,gzip,collections,pathlib,model as m,hashlib
D=m.D;V=D.parent/'ver';out=[]
for mode in ('normal','expert'):
 p=V/'runs'/f'closure_{mode}';meta=json.load(open(D/f'closure_{mode}.json'));rom=(p/'loaded.bin').read_bytes();assert rom==m.ROM
 rows={};prev=None;poll=[];read={};joy=[];sw=[];stack=0
 for l in gzip.open(p/'tia.log.gz','rt'):
  q=l.strip().split(',');k=q[0]
  if k=='H5_FIXTURE_READBACK':read[int(q[1])]=bytes.fromhex(q[2])
  elif k=='HEALTH_TIMINT':poll.append(list(map(int,q[1:5])))
  elif k=='H5_RIOT_INPUT':(joy if q[2]=='640' else sw).append(int(q[3]))
  elif k=='SAFE_STACK':stack=max(stack,255-int(q[2]))
  elif k=='CABIN_FRAME':
   n=int(q[1]);r=bytes.fromhex(q[3]);rows[n]=(int(q[2]),r,poll,joy,sw,stack,prev);prev=r;poll=[];joy=[];sw=[];stack=0
 assert len(rows)==45 and len(read)==len(meta)
 for i,q in enumerate(meta,11):
  assert read[i].hex()==q['raw'];sc,post,polls,joy,sw,stack,prev=rows[i];assert len(polls)==2 and sw
  c=m.CPU();pred=c.full(read[i]+prev[117:],joy[-1] if joy else 255,sw[-1],post[110]);diff=[hex(k+128) for k,(a,b) in enumerate(zip(c.mem[128:256],post)) if a!=b];v,o=[x[1] for x in polls];status=[x[3] for x in polls];cut=(post[24]-read[i][24])&255;rank=(post[32]-read[i][32])&255;mon=(post[33]-read[i][33])&255;door=sum(a!=b for a,b in zip(read[i][77:79],post[77:79]));rec=dict(mode=mode,frame=i,tag=q['tag'],vb=v,os=o,lines=sc,next_lines=rows[i+1][0],flags=status,stack=stack,model=pred,diff=diff,cut=cut,rank=rank,monster=mon,door=door,raw=read[i].hex(),post=post.hex(),joy=joy[-1] if joy else None,switch=sw[-1],fire=post[110]);out.append(rec)
  print(mode,i,q['tag'],v,o,sc,status,'cut',cut,'door',door,'model',pred[:2],diff)
(D/'native_results.json').write_text(json.dumps(out,indent=2));print('SUMMARY',len(out),'maxVB',max(x['vb'] for x in out),'maxOS',max(x['os'] for x in out),'overVB',sum(x['vb']>2600 for x in out),'overOS',sum(x['os']>2150 for x in out),'raster',collections.Counter(x['lines'] for x in out),'timer flags',collections.Counter(tuple(x['flags']) for x in out),'model unmatched',sum(list(x['model'][:2])!=[x['vb'],x['os']] or bool(x['diff']) for x in out))
