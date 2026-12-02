"""Result kernel pixel and record lifecycle oracle, independent of changed panel tables."""
from pathlib import Path
import sys,re,csv,json,collections,gzip,struct
import numpy as np
from PIL import Image
D=Path(sys.argv[1]);S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
T={int(n):bytes.fromhex(h) for _,n,sc,h in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
manifest={int(r['frame']) for r in csv.DictReader((D/'frame-manifest.csv').open())}
tables={k:list(map(int,v.split(','))) for k,v in re.findall(r'^(Menu\w+)\n\s+byte ([\d,]+)',Path('fullgame/result_data.inc').read_text(),re.M)}
def v(r,k):return r[S[k]]
def tm(r):return v(r,'MinBin'),v(r,'SecBin')
def rec(r):return tuple(r[S['BestNormalMin']:S['BestExpertSec']+1])
def best(r):return rec(r)[2:4] if v(r,'RunMode')&64 else rec(r)[:2]
def half(a,b,c):return [((a>>(i+4))&1) for i in range(4)]+[((b>>(7-i))&1) for i in range(8)]+[((c>>i)&1) for i in range(8)]
def row(q):return np.repeat(half(*q[:3])+half(*q[3:]),4).astype(np.uint8)
def menu(r):
    a=np.zeros((240,160),np.uint8)
    for start,off,color in [(23,0,0x38),(59,5,0x2a),(129,10,0x2a)]:
        for i in range(5):a[start+6*i:start+6*(i+1)]=row([tables[k][off+i] for k in ('MenuL0','MenuL1','MenuL2','MenuR0','MenuR1','MenuR2')])*color
    for start,tt,color in [(92,tm(r),0x0e),(162,best(r),0x1e)]:
        digits=[tt[0]//10,tt[0]%10,tt[1]//10,tt[1]%10]
        for i in range(5):a[start+6*i:start+6*(i+1)]=row([0,0,tables['MenuDL0'][digits[0]*5+i]|tables['MenuDL1'][digits[1]*5+i],tables['MenuColon'][i],tables['MenuDR0'][digits[2]*5+i]|tables['MenuDR1'][digits[3]*5+i],0])*color
    return a
C=collections.Counter();cache={}
with gzip.open(D/'native-frames.gz','rb') as f:
    size=struct.unpack('<I',f.read(4))[0]
    for n in range(1,max(manifest)+1):
        idx,cyc,sample=struct.unpack('<QQQ',f.read(24));a=np.frombuffer(f.read(size),np.uint8).reshape(320,160)
        if n not in manifest:continue
        p,r=T[n-1],T[n]
        if v(r,'Dead')==72 and v(p,'Dead')==71:
            want=list(rec(p));mode=v(r,'RunMode');off=2 if mode&64 else 0
            if not mode&128:want[off:off+2]=max(tuple(want[off:off+2]),tm(r))
            assert rec(r)==tuple(want);C['completed_deaths']+=1;C['record_updates']+=rec(r)!=rec(p)
        else:assert rec(r)==rec(p)
        if v(p,'Dead') and not v(r,'Dead'):
            assert rec(r)==rec(p) and tm(r)==(0,0);C['record_preserving_resets']+=1
        if v(p,'Dead')>=72:
            k=(tm(p),best(p));expected=cache.get(k)
            if expected is None:expected=cache.setdefault(k,menu(p))
            C['result_frames']+=1;C['result_pixel_mismatch']+=int((a[:240]!=expected).sum())
        if not v(p,'Dead') and not v(r,'Dead'):
            C['expert_frames' if v(r,'RunMode')&64 else 'normal_frames']+=1
assert C['result_frames'] and C['result_pixel_mismatch']==0 and C['record_preserving_resets'] and C['normal_frames'] and C['expert_frames'],C
(D/'result-native-summary.json').write_text(json.dumps(dict(C),indent=2));print(json.dumps(dict(C),indent=2))
