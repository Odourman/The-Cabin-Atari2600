"""Deterministic catalogue; monotone rows, straight/90-degree turns, H12/V16 clearance.
Greedy coverage selects 8 paths per root. Generate compact native ROM tables."""
import random,json
from pathlib import Path
R=random.Random(20261130)
D=((1,0),(-1,0),(0,1),(0,-1))
W=26;H=13;MASK=(1<<(W*H))-1
LEFT=sum(1<<(y*W) for y in range(H));RIGHT=LEFT<<(W-1)
ANCHOR=MASK&~RIGHT&((1<<(W*(H-1)))-1)
DOORS=[sum(1<<(y*W+x) for y in range(5,7)) for x in (0,W-2)]
def safe(occ):
    free=ANCHOR&~(occ|(occ>>1)|(occ>>W)|(occ>>(W+1)))
    if not free or not all(free&d for d in DOORS):return False
    reach=free&-free
    while True:
        n=reach|((((reach&~RIGHT)<<1)|((reach&~LEFT)>>1)|(reach<<W)|(reach>>W))&free)
        if n==reach:return reach==free
        reach=n
def legal(p,q,d,o):
    x,y=q;dx,dy=D[d]
    if not(0<=x<26 and 0<=y<13) or y in ((11,12) if o==0 else (0,1)):return False
    if y in (0,1,11,12):
        if x!=13:return False
    elif not 2<=x<=23:return False
    return not any(x-(0 if dx==1 else 3)<=a<=x+(0 if dx==-1 else 3) and y-(0 if dy==1 else 2)<=b<=y+(0 if dy==-1 else 2) for a,b in p)
def route(o):
    p=[(13,12 if o else 0)];d=3 if o else 2;occ=1<<(p[0][1]*W+13)
    for _ in range(80):
        ds=[d]*4+[3 if o else 2,0,1];R.shuffle(ds)
        for k in ds:
            x,y=p[-1];dx,dy=D[k];q=(x+dx,y+dy)
            if legal(p,q,k,o) and sum(b==q[1] for a,b in p)<10:
                no=occ|1<<(q[1]*W+q[0])
                if safe(no):p.append(q);d=k;occ=no;break
        else:break
    return p
pool=[[p for _ in range(9000) if len(p:=route(o))>=18] for o in range(2)]
lib=[[],[]];seen=set()
for i in range(16):
    o=i%2
    p=max(pool[o],key=lambda p:10*sum(q not in seen for q in p)+.15*len(p))
    lib[o].append(p);seen.update(p);pool[o].remove(p)
paths=lib[0]+lib[1]
# RR1 SAFE precondition: reject any same-owner distinct path whose
# complete sequence is a prefix of another (including equal paths).
# Deliberately not an assert: cannot be disabled with python -O.
if len(paths)!=16 or any(paths[i]==paths[j][:len(paths[i])]
    for i in range(16) for j in range((i//8)*8,(i//8)*8+8) if i!=j):
    raise RuntimeError("RR1 SAFE: full path can extend or duplicate within owner group")
required={(x,y) for y in range(2,11) for x in range(2,24)}|{(13,y) for y in (0,1,11,12)}
assert seen==required,sorted(required-seen)
used={(-1,-1)}
for p in paths:
    for k,(x,y) in enumerate(p):
        xs=[a for a,b in p[:k+1] if b==y]
        used.add((min(xs),max(xs)))
spans=[(-1,-1)]+sorted(used-{(-1,-1)})
assert all(hi<=23 for lo,hi in spans)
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
# VBLANK recovery: exact compressed cumulative masks, sorted descending.
alt_offsets=[]; alt_rows=[]
for i in range(16):
    row=lcp[i*8:(i+1)*8]
    alt_offsets.append(len(alt_rows))
    for threshold in sorted({v for j,v in enumerate(row) if j!=i%8},reverse=True):
        mask=sum(1<<j for j,v in enumerate(row) if j!=i%8 and v>=threshold)
        # Encode singletons as ordinals; all multi masks >= 17.
        assert mask and (mask & (mask-1) == 0 or mask >= 8)
        alt_rows.extend([threshold+1,mask.bit_length()-1 if mask & (mask-1) == 0 else mask])
    alt_rows.append(0)
assert len(alt_offsets)+len(alt_rows)<=128
alt_rows.extend([0]*(128-len(alt_offsets)-len(alt_rows)))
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
(out/'render_data.inc').write_text('        align 256\n'+emit('FullRows',full)+''.join(('        align 256\n' if i<3 else '')+emit('Mask'+str(i),[masks(*s)[i] for s in spans])+('        include "seam.inc"\n' if i==0 else '        include "clock_bcd.inc"\n' if i==1 else '') for i in range(4)))
(out/'logic_data.inc').write_text(emit('FullRows',full)+emit('Entries',entry)+('''; RR1: reserved legacy Starts table; retain historical start in catalog.json.
        if * != $F43C
        err
        endif
RR1StartsReserved
        include "h5_cl.inc"
        if * > $F500
        err
        endif
        ds $F500-*,$00
ThirdTable
        byte 0,0,0,1,1,1,2,2,2,3,3,3,4,4,4,5,5,5,6,6,6,7,7,7,8,8,8,9,9,9,10,10,10,11,11,11,12,12,12,13,13,13,14,14,14,15,15,15,16,16,16,17,17
        ds $F53C-*,$00
RR1StartsReservedEnd
        if * != $F53C
        err
        endif
''')+emit('SpanLo',[255 if a<0 else a for a,b in spans])+emit('SpanHi',[0 if b<0 else b for a,b in spans])+emit('PathLength',length)+emit('PrefixLo',['<PrefixData+'+str(a) for a in offset])+emit('PrefixHi',['> (PrefixData+'+str(a)+')' for a in offset])+emit('AltOffset',alt_offsets)+emit('AltRows',alt_rows)+emit('PrefixData',prefix))
# Fix expression parentheses for DASM.
s=(out/'logic_data.inc').read_text()
import re
s=re.sub(r'<PrefixData\+(\d+)',r'<(PrefixData+\1)',s).replace('> (','>(')
(out/'logic_data.inc').write_text(s)
# Downward-closed exact prefix compatibility table. Each threshold includes
# cross-vine H3/V2 clearance, connected conservative 2x2 anchors and both doors.
def prefix(p):
    occ=[0];avoid=[0]
    for x,y in p:
        occ.append(occ[-1]|1<<(y*W+x))
        avoid.append(avoid[-1]|sum(1<<(b*W+a) for b in range(max(0,y-2),min(H,y+3)) for a in range(max(0,x-3),min(W,x+4))))
    return occ,avoid
prefixes=list(map(prefix,paths));thresholds=[];pair_offsets=[];pair_data=[];reachable=set()
for i in range(8):
    aa,av=prefixes[i]
    for k in range(8,16):
        bb,_=prefixes[k];lim=len(bb)-1;table=[]
        for na,a0 in enumerate(aa):
            for nb in range(lim+1):
                if bb[nb]&av[na] or not safe(a0|bb[nb]):
                    lim=nb-1;break
            assert lim>=0
            table.append(lim)
            if lim>=0:reachable.update(paths[i][:na]);reachable.update(paths[k][:lim])
        pair_offsets.append(len(pair_data));pair_data.extend(table);thresholds.append(table)
assert reachable==required
(out/'pair_data.inc').write_text(emit('PairLo',['<(PairData+'+str(x)+')' for x in pair_offsets])+emit('PairHi',['>(PairData+'+str(x)+')' for x in pair_offsets])+emit('PairData',pair_data))
(out/'catalog.json').write_text(json.dumps(dict(paths=paths,spans=spans,coverage=len(seen),lengths=length,full=full,entry=entry,start=start,lcp=lcp,thresholds=thresholds,required=sorted(required),pair_bytes=len(pair_data)+128),indent=1))
print('catalog',len(paths),'coverage',len(seen),'lengths',length,'span codes',len(spans))
