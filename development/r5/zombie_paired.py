"""Compare two actual native runs with identical external controller samples.
Require all raw pixel changes inside union of P1 masks, no change to protected RAM,
CPU cycles, audio, scheduling, or axes/axe/other objects."""
import csv,gzip,struct,hashlib,json,re,collections,sys,itertools
from pathlib import Path
import numpy as np
A,B=map(Path,sys.argv[1:3])
def trace(d):
    return {int(n):(int(sc),bytes.fromhex(h)) for _,n,sc,h in (l.split(',') for l in (d/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
def records(d):
    with gzip.open(d/'native-frames.gz','rb') as f,gzip.open(d/'p1-mask.gz','rb') as g:
        assert struct.unpack('<I',f.read(4))[0]==51200
        while True:
            h=f.read(24);m=g.read(8)
            if not h:
                assert not m;return
            n,c,s=struct.unpack('<QQQ',h);assert n==struct.unpack('<Q',m)[0]
            a=f.read(51200);b=g.read(51200);assert len(a)==len(b)==51200
            yield n,c,s,np.frombuffer(a,np.uint8),np.frombuffer(b,np.uint8).astype(bool)
T,U=trace(A),trace(B);ma={int(r['frame']):r for r in csv.DictReader((A/'frame-manifest.csv').open())};mb={int(r['frame']):r for r in csv.DictReader((B/'frame-manifest.csv').open())}
assert list(ma)==list(mb) and len(ma)==18000
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(B/'bank3.sym').read_text(),re.M)}
keys=('Base','Length','Limit','Timer','GirlX','GirlY','MonDir','PrevFire','Cool','Rand','Tick','Aim','Cuts','Growth','InitFlag','Dead','MinBin','SecBin','FrameCnt','HP','MonsterX','MonsterY','DoorTimer','DoorOpen','Speed','SpeedAcc','Stun','ChaseDir','Knock','XFrac','YFrac','Facing','Walk','Swing','SndA','SndB','VineDamage','VineHits','MonsterHits','SwingAim','BestNormalMin','BestNormalSec','BestExpertMin','BestExpertSec','RunMode')
double={'Base','Length','Limit','Timer','HP','MonsterX','MonsterY','DoorTimer','DoorOpen','Speed','SpeedAcc','Stun','ChaseDir','Knock','VineDamage'}
def state(r):return tuple(r[S[k]+i] for k in keys for i in range(2 if k in double else 1))+(r[S['Input']]&128,)
def actor(p):
    v=lambda k,i=0:p[S[k]+i]
    if v('Dead')>=72:return 'result'
    md=(v('MonDir')+1)&255;sw=v('Swing')
    if sw and md&1:return 'axe'
    i=(md>>1 if sw else md)&1
    if not v('HP',i):i^=1
    return 'monster' if v('HP',i) else 'axe' if sw else 'empty'
C=collections.Counter()
with (B/'zombie-paired.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['frame','actor','outside_p1_pixels','mask_changed','state_equal','cycles_equal','old_area','new_area','old_span','new_span'])
    for a,b in itertools.zip_longest(records(A),records(B)):
        assert a is not None and b is not None and a[:3]==b[:3]
        n=a[0]
        if n not in ma:continue
        assert hashlib.sha256(a[3].tobytes()).hexdigest()==ma[n]['pixel_sha256'] and hashlib.sha256(b[3].tobytes()).hexdigest()==mb[n]['pixel_sha256']
        assert T[n][0]==U[n][0]==262
        p,q=T[n-1][1],U[n-1][1];same=state(p)==state(q) and state(T[n][1])==state(U[n][1])
        assert actor(p)==actor(q);k=actor(p);C[k]+=1
        diff=a[3]!=b[3];md=int((a[4]!=b[4]).sum());outside=int((diff&~(a[4]|b[4])).sum())
        C['frames']+=1;C['state_mismatch']+=not same;C['outside_p1']+=outside
        if k!='monster':C['non_monster_diff']+=int(diff.sum())+md
        else:C['lost_visibility']+=bool(a[4].any() and not b[4].any())
        def span(m):
            y=np.where(m.reshape(320,160))[0];return int(y.max()-y.min()+1) if len(y) else 0
        sa,sb=span(a[4]),span(b[4]);C['new_span_gt16']+=sb>16 and sa<=16;C['old_span_gt16']+=sa>16;C['candidate_span_gt16']+=sb>16
        w.writerow([n,k,outside,md,int(same),1,int(a[4].sum()),int(b[4].sum()),sa,sb])
def aud(d):
    out=[];pending=[]
    for l in (d/'tia.log').read_text().splitlines():
        if l.startswith('CABIN_AUDIO,'):pending.append(l)
        if l.startswith('CABIN_FRAME,'):
            if int(l.split(',')[1]) in ma:out.extend(pending)
            pending=[]
    return out
aa,ab=aud(A),aud(B);C['audio_register_writes']=len(aa);C['audio_equal']=int(aa==ab);C['pcm_equal']=int((A/'audio-trim.s16').read_bytes()==(B/'audio-trim.s16').read_bytes())
(B/'zombie-paired.json').write_text(json.dumps(dict(C),indent=2));print(json.dumps(dict(C),indent=2))
assert C['frames']==18000 and C['monster']>0
assert all(C[k]==0 for k in ('state_mismatch','outside_p1','non_monster_diff','lost_visibility','new_span_gt16'))
assert C['audio_equal']==C['pcm_equal']==1
