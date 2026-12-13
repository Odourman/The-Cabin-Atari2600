"""Trace arithmetic for proposed local RectService reorganizing only, no binary edits."""
import profile as p,json,random,collections
m=p.m;D=p.D;S=m.S;s=S[3];R=lambda b,n,i=0:m.ROM[b*4096+(S[b][n]&4095)+i]
vs=json.load(open(D/'results/profiles.json'));raw=bytearray.fromhex(vs['normal_11']['pre']);rng=random.Random(8260)
paths=json.load(open(D/'core/src/combined/catalog.json'))['paths'];states=[]
for i,path in enumerate(paths):
 for L in range(len(path)+1):
  row=path[L-1][1] if L else (12 if i>=8 else 0);ptr=R(1,'PrefixLo',i)+256*R(1,'PrefixHi',i);part=m.ROM[4096+(ptr&4095)+L-1] if L else 0;states.append((i,L,i*16,i*16+row,part))
lo=[a for a in states if a[0]<8];hi=[a for a in states if a[0]>=8];hist=collections.Counter();minv=None;maxv=None
for n in range(4096):
 ram=bytearray(raw)
 for o,a in enumerate((rng.choice(lo),rng.choice(hi))):
  for name,val in zip(('Length','Base','Limit','Partial'),a[1:]):ram[s[name]+o-128]=val
 x=rng.randrange(104);y=rng.randrange(100);w=rng.randrange(10);h=rng.randrange(16)
 for name,val in zip(('RectX','RectY','RectW','RectH'),(x,y,w,h)):ram[s[name]-128]=val
 c=m.CPU();c.prepare(bytes(ram));c.trace_enabled=True;t=c.call('RectService',0,0,0,1);pcs=[(pc,op,a) for b,pc,op,cy,a,*rest in c.trace if b==1]
 nrow=sum(pc==S[1]['RectRow'] for pc,_,_ in pcs);nup=sum(pc==S[1]['RectUpper'] for pc,_,_ in pcs);nf=sum(pc in (0xf076,0xf09f) for pc,_,_ in pcs);np=sum(pc in (S[1]['RectLowerCode'],S[1]['RectUpperCode']) and a!=0 and j>0 and pcs[j-1][0] in (S[1]['RectLowerPartial'],S[1]['RectUpperPartial']) for j,(pc,op,a) in enumerate(pcs))
 saving=2*(nrow+nup+int(bool(c.c)))+5*nf-3*np+5*max(0,nrow-1)-(3 if nrow and not c.c else 0)
 assert saving>=-5,(nrow,nup,nf,np,c.c,saving)
 hist[(bool(c.c),saving)]+=1;v=dict(save=saving,old=13+t,projected=13+t-saving,hit=bool(c.c),rows=nrow,upper=nup,full=nf,partial=np,ram=ram.hex())
 if minv is None or saving<minv['save']:minv=v
 if maxv is None or saving>maxv['save']:maxv=v
res=dict(cases=sum(hist.values()),hist=[[*k,v] for k,v in sorted(hist.items())],worst=minv,best=maxv,local_static_bound='at most two nonzero partial branches per scan, one per owner; at least 2 cycles per scanned owner; terminal miss +3; conditional lower bound -5 with no placement/page changes')
(D/'results/local_rect_cost.json').write_text(json.dumps(res,indent=2));print('cases',res['cases'],'worst',minv,'best',maxv)
