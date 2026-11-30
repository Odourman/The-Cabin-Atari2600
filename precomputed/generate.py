"""Deterministic catalogue; monotone rows, straight/90-degree turns, H12/V16 clearance.
Greedy coverage selects 8 paths per root. Generate compact native ROM tables."""
import random,json
from pathlib import Path
R=random.Random(20261130)
D=((1,0),(-1,0),(0,1),(0,-1))
def legal(p,q,d,o):
    x,y=q;dx,dy=D[d]
    if not(0<=x<26 and 0<=y<13) or (y in (0,12) and x!=13) or y==(0 if o else 12):return False
    return not any(x-(0 if dx==1 else 3)<=a<=x+(0 if dx==-1 else 3) and y-(0 if dy==1 else 2)<=b<=y+(0 if dy==-1 else 2) for a,b in p)
def route(o):
    p=[(13,12 if o else 0)];d=3 if o else 2
    for _ in range(80):
        ds=[d]*4+[3 if o else 2,0,1];R.shuffle(ds)
        for k in ds:
            x,y=p[-1];dx,dy=D[k];q=(x+dx,y+dy)
            if legal(p,q,k,o) and sum(b==q[1] for a,b in p)<10:
                p.append(q);d=k;break
        else:break
    return p
pool=[[p for _ in range(9000) if len(p:=route(o))>=20] for o in range(2)]
lib=[[],[]];seen=set()
for i in range(16):
    o=i%2
    p=max(pool[o],key=lambda p:10*sum(q not in seen for q in p)+.15*len(p))
    lib[o].append(p);seen.update(p);pool[o].remove(p)
paths=lib[0]+lib[1]
required={(x,y) for y in range(1,12) for x in range(26)}|{(13,0),(13,12)}
assert seen==required,sorted(required-seen)
spans=[(-1,-1)]+[(x,x+n-1) for n in range(1,11) for x in range(27-n)]
assert len(spans)<256
codes={p:i for i,p in enumerate(spans)}
full=[];entry=[];start=[];prefix=[];offset=[];length=[];lcp=[]
for i,p in enumerate(paths):
    offset.append(len(prefix));length.append(len(p))
    for k,(x,y) in enumerate(p):
        assert k==0 or legal(p[:k],(x,y),D.index((x-p[k-1][0],y-p[k-1][1])),i//8)
        xs=[a for a,b in p[:k+1] if b==y];prefix.append(codes[min(xs),max(xs)])
    for y in range(16):
        cells=[(k,x) for k,(x,r) in enumerate(p) if r==y]
        if cells:
            xs=[x for k,x in cells];full.append(codes[min(xs),max(xs)])
            entry.append(cells[0][0]);start.append(xs[0]|(128 if xs[-1]<xs[0] else 0))
        else:full.append(0);entry.append(255);start.append(0)
    for q in paths[i//8*8:i//8*8+8]:
        n=0
        for a,b in zip(p,q):
            if a!=b:break
            n+=1
        lcp.append(n)
def emit(n,a):
    return n+'\n'+''.join('        byte '+','.join(str(x) for x in a[i:i+16])+'\n' for i in range(0,len(a),16))
def masks(lo,hi):
    c=[False]*40
    for x in range(lo,hi+1):
        if lo>=0:c[x+7]=True
    z=[]
    for off in (0,20):
        b=c[off:off+20]
        z += [sum(b[i]<<(i+4) for i in range(4)),sum(b[i+4]<<(7-i) for i in range(8)),sum(b[i+12]<<i for i in range(8))]
    return z[1:]
out=Path(__file__).parent
(out/'render_data.inc').write_text('        align 256\n'+emit('FullRows',full)+''.join('        align 256\n'+emit('Mask'+str(i),[masks(*s)[i] for s in spans]) for i in range(5)))
(out/'logic_data.inc').write_text(emit('FullRows',full)+emit('Entries',entry)+emit('Starts',start)+emit('SpanLo',[255 if a<0 else a for a,b in spans])+emit('SpanHi',[0 if b<0 else b for a,b in spans])+emit('PathLength',length)+emit('PrefixLo',['<PrefixData+'+str(a) for a in offset])+emit('PrefixHi',['> (PrefixData+'+str(a)+')' for a in offset])+emit('LCP',lcp)+emit('PrefixData',prefix))
# Fix expression parentheses for DASM.
s=(out/'logic_data.inc').read_text()
import re
s=re.sub(r'<PrefixData\+(\d+)',r'<(PrefixData+\1)',s).replace('> (','>(')
(out/'logic_data.inc').write_text(s)
(out/'catalog.json').write_text(json.dumps(dict(paths=paths,spans=spans,coverage=len(seen),lengths=length,full=full,entry=entry,start=start,lcp=lcp),indent=1))
print('catalog',len(paths),'coverage',len(seen),'lengths',length,'span codes',len(spans))
