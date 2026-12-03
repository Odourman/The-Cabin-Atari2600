"""Strict differential residual gate for inherited A2 P1 anomalies.
Compare actual hardware masks against each ROM's own expected odd-row/hinge
sampling. Existing extra/missing pixels must match exactly, not merely counts.
All visible pixel changes must remain inside the expected monster union.
"""
import gzip,struct,csv,re,sys,json,collections,itertools
from pathlib import Path
import numpy as np
from PIL import Image
A,B=map(Path,sys.argv[1:3])
def symbols(d,bank,offset):
    return {m[1]:int(m[2],16)-offset for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(d/f'bank{bank}.sym').read_text(),re.M)}
S=symbols(A,3,128);S0=[symbols(d,0,0xf000) for d in (A,B)]
T={int(n):bytes.fromhex(h) for _,n,sc,h in (l.split(',') for l in (A/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
manifest={int(r['frame']) for r in csv.DictReader((A/'frame-manifest.csv').open())}
rom=[(d/'TheCabin_NTSC_F6.bin').read_bytes() for d in (A,B)]
configs=[json.loads((d/'monster_size.json').read_text()) for d in (A,B)]
pal=np.array(json.loads((B/'palette.json').read_text()),np.uint8)
def streams(d):
    with gzip.open(d/'native-frames.gz','rb') as f,gzip.open(d/'p1-mask.gz','rb') as g:
        assert struct.unpack('<I',f.read(4))[0]==51200
        while True:
            h=f.read(24);m=g.read(8)
            if not h:
                assert not m;return
            n,c,s=struct.unpack('<QQQ',h);assert n==struct.unpack('<Q',m)[0]
            a=f.read(51200);b=g.read(51200);assert len(a)==len(b)==51200
            yield n,c,s,np.frombuffer(a,np.uint8).reshape(320,160),np.frombuffer(b,np.uint8).reshape(320,160).astype(bool)
def classify(p):
    v=lambda k,i=0:p[S[k]+i]
    if v('Dead')>=72:return 'result',None
    md=(v('MonDir')+1)&255;sw=v('Swing')
    if sw and md&1:return 'axe',None
    i=(md>>1 if sw else md)&1
    if not v('HP',i):i^=1
    return ('monster',(v('MonsterX',i),v('MonsterY',i),(v('Tick')>>3)&3,v('ChaseDir',i)==1)) if v('HP',i) else ('axe' if sw else 'empty',None)
def expected(z,info):
    x,y,p,flip=info;px=x+32
    off=S0[z]['Sprite'+str(configs[z].get('sprite_ids',[5,6])[configs[z].get('gait',[0,1,0,1])[p]])];q=rom[z][off:off+16]
    bm=np.array([[bool(v&(128>>i)) for i in range(8)] for v in q])
    bm=np.repeat(bm[:,::-1] if flip else bm,2,axis=1)
    out=np.zeros((320,160),bool)
    for line in range(1,100):
        src=(39 if line in (41,42) else (line-1)//2*2+1)-y
        if 0<=src<16:out[78+line,px:px+16]=bm[src]
    return out
C=collections.Counter();witness=[]
with (B/'zombie-residual.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['frame','actor','base_extra','new_extra','base_missing','new_missing','extra_diff','missing_diff','visible_outside_expected'])
    for a,b in itertools.zip_longest(streams(A),streams(B)):
        assert a is not None and b is not None and a[:3]==b[:3]
        n=a[0]
        if n not in manifest:continue
        k,info=classify(T[n-1]);C['frames']+=1
        e0=e1=m0=m1=ed=md=outside=0
        if k in ('monster','empty'):
            ea,eb=(expected(0,info),expected(1,info)) if info else (np.zeros_like(a[4]),np.zeros_like(b[4]))
            xa,xb=a[4]&~ea,b[4]&~eb;ya,yb=ea&~a[4],eb&~b[4]
            e0,e1,m0,m1=[int(x.sum()) for x in (xa,xb,ya,yb)]
            ed=int((xa!=xb).sum());md=int((ya!=yb).sum())
            outside=int(((a[3]!=b[3])&~(ea|eb)).sum())
            if any((e0,e1,m0,m1,ed,md,outside)):
                item=dict(frame=n,actor=k,info=info,base_extra=e0,new_extra=e1,base_missing=m0,new_missing=m1,extra_diff=ed,missing_diff=md,visible_outside_expected=outside,base_extra_yx=np.argwhere(xa).tolist(),new_extra_yx=np.argwhere(xb).tolist())
                witness.append(item)
                if len(witness)<=8:
                    Image.fromarray(pal[np.concatenate([a[3][:240],b[3][:240]],axis=1)]).resize((1280,480),Image.Resampling.NEAREST).save(B/f'residual-frame{n}.png')
        else:
            outside=int((a[3]!=b[3]).sum());ed=int((a[4]!=b[4]).sum())
        C.update(dict(base_extra=e0,candidate_extra=e1,base_missing=m0,candidate_missing=m1,extra_diff=ed,missing_diff=md,visible_outside_expected=outside,base_residual_frames=int(bool(e0 or m0)),new_residual_frames=int(bool(e1 or m1))))
        w.writerow([n,k,e0,e1,m0,m1,ed,md,outside])
out=dict(counts=dict(C),witnesses=witness,rule='Absolute A2 anomalies retained as failures of absolute oracle; no new/different residual pixel or visible outside expected monster union permitted.')
(B/'zombie-residual.json').write_text(json.dumps(out,indent=2));print(json.dumps(dict(C),indent=2))
assert C['frames']==18000 and C['extra_diff']==C['missing_diff']==C['visible_outside_expected']==0
