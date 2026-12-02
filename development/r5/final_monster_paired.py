"""Paired native Stella raw frames, identical sampled external input stream.
Classify P1 correlated changes; do not treat black background as hardware object ID.
"""
from pathlib import Path
import csv,gzip,struct,hashlib,json,re,collections,sys
import numpy as np
from PIL import Image
A,B=map(Path,sys.argv[1:3])
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(B/'bank3.sym').read_text(),re.M)}
def trace(D):
    return {int(n):(int(sc),bytes.fromhex(h)) for _,n,sc,h in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
T,U=trace(A),trace(B)
ma={int(r['frame']):r for r in csv.DictReader((A/'frame-manifest.csv').open())}
mb={int(r['frame']):r for r in csv.DictReader((B/'frame-manifest.csv').open())}
assert list(ma)==list(mb) and len(ma)==18000
assert 'CABIN_INPUT_COMPLETE' in (B/'tia.log').read_text() and 'CABIN_GZIP_COMPLETE' in (B/'tia.log').read_text()
assert 'CABIN_INPUT_COMPLETE' in (A/'tia.log').read_text() and 'CABIN_GZIP_COMPLETE' in (A/'tia.log').read_text()
roms=[(d/'TheCabin_NTSC_F6.bin').read_bytes() for d in (A,B)]
pal=np.array(json.loads((B/'palette.json').read_text()),np.uint8)
def v(r,k,i=0):return r[S[k]+i]
def bitmap(which,pose,flip):
    off=(0x6c3,0x727)[pose];m=np.array([[bool(z&(1<<(7-k))) for k in range(8)] for z in roms[which][off:off+12]])
    return m[:,::-1] if flip else m
def girl(r):
    pose=1+((v(r,'Tick')>>3)&1) if v(r,'Walk') else 0
    offs=[int(re.search(r'^Sprite'+str(p)+r'\s+([0-9a-fA-F]+)',(B/'bank0.sym').read_text(),re.M)[1],16)-0xf000 for p in range(3)]
    m=np.array([[bool(z&(1<<(7-k))) for k in range(8)] for z in roms[0][offs[pose]:offs[pose]+12]])
    return m[:,::-1] if v(r,'Facing')&8 else m
def pts(m,x,y):return {(x+int(xx),y+int(yy)) for yy,xx in zip(*np.where(m))}
def actor(r):
    md=(v(r,'MonDir')+1)&255;sw=v(r,'Swing')
    if sw and md&1:return None
    i=(md>>1 if sw else md)&1
    if not v(r,'HP',i):i^=1
    return i if v(r,'HP',i) else None
def records(f):
    sz=struct.unpack('<I',f.read(4))[0];assert sz==51200
    while True:
        h=f.read(24)
        if not h:return
        assert len(h)==24
        n,c,s=struct.unpack('<QQQ',h);raw=f.read(sz);assert len(raw)==sz
        yield n,c,s,raw
C=collections.Counter();groups=collections.Counter();examples={};fair=collections.Counter();audio=[]
# Persistent and render-selection state must be identical; ignore bus-floating input low bits.
keys=('Base','Length','Limit','Timer','GirlX','GirlY','MonDir','PrevFire','Cool','Rand','Tick','Aim','Cuts','Growth','InitFlag','Dead','MinBin','SecBin','FrameCnt','HP','MonsterX','MonsterY','DoorTimer','DoorOpen','Speed','SpeedAcc','Stun','ChaseDir','Knock','XFrac','YFrac','Facing','Walk','Swing','SndA','SndB','VineDamage','VineHits','MonsterHits','SwingAim','BestNormalMin','BestNormalSec','BestExpertMin','BestExpertSec','RunMode')
double={'Base','Length','Limit','Timer','HP','MonsterX','MonsterY','DoorTimer','DoorOpen','Speed','SpeedAcc','Stun','ChaseDir','Knock','VineDamage'}
def state(r):return tuple(v(r,k,i) for k in keys for i in range(2 if k in double else 1))+(v(r,'Input')&128,)
with gzip.open(A/'native-frames.gz','rb') as fa,gzip.open(B/'native-frames.gz','rb') as fb,(B/'paired-frame-audit.csv').open('w',newline='') as fo:
    w=csv.writer(fo);w.writerow(['frame','actor','pose','flip','x','y','changed_pixels','outside_p1','old_span','new_span','old_exact','new_exact','same_persistent_state','cycle_equal'])
    import itertools
    for ar,br in itertools.zip_longest(records(fa),records(fb)):
        assert ar and br and ar[:3]==br[:3],(ar[:3] if ar else None,br[:3] if br else None)
        n,c,s,ra=ar;rb=br[3]
        if n not in ma:continue
        assert hashlib.sha256(ra).hexdigest()==ma[n]['pixel_sha256'] and hashlib.sha256(rb).hexdigest()==mb[n]['pixel_sha256']
        assert T[n][0]==U[n][0]==262
        p,r=T[n-1][1],T[n][1];q,u=U[n-1][1],U[n][1]
        same=state(p)==state(q) and state(r)==state(u)
        C['matched_frames']+=1;C['state_mismatch']+=not same
        a=np.frombuffer(ra,np.uint8).reshape(320,160);b=np.frombuffer(rb,np.uint8).reshape(320,160);diff=a!=b
        i=actor(p) if v(p,'Dead')<72 else None
        count=int(diff.sum());outside=count;oldspan=newspan=0;oe=ne=False;x=y=pose=flip=''
        if i is not None:
            x,y=v(p,'MonsterX',i)+31,v(p,'MonsterY',i)+78
            pose=(v(p,'Tick')>>3)&1;flip=v(p,'ChaseDir',i)==1
            old,new=bitmap(0,pose,flip),bitmap(1,pose,flip)
            # P1 is shifted in inherited seam cases; bound all differences to local P1 rectangle.
            allow=np.zeros_like(diff);allow[max(0,y-2):min(320,y+16),max(0,x-1):min(160,x+9)]=True
            outside=int((diff&~allow).sum())
            C['monster_scheduled']+=1;C['changed_monster_frames']+=count>0
            C['non_black_changes']+=int((diff&(a!=0)&(b!=0)).sum())
            def span(im):
                z=im[max(78,y-2):min(178,y+16),max(28,x):min(132,x+8)]==0
                yy,xx=np.where(z);return int(yy.max()-yy.min()+1) if len(yy) else 0
            oldspan,newspan=span(a),span(b)
            C['old_span_over12']+=oldspan>12;C['new_span_over12']+=newspan>12
            C['new_only_span_over12']+=newspan>12 and oldspan<=12
            C['old_only_span_over12']+=oldspan>12 and newspan<=12
            C['lost_correlated_visibility']+=oldspan>0 and newspan==0
            def exact(im,m):
                return any(np.array_equal(im[z:z+12,x:x+8]==0,m) for z in range(max(78,y-1),min(166,y+1)+1))
            oe,ne=exact(a,old),exact(b,new)
            C['old_exact']+=oe;C['new_exact']+=ne;C['old_exact_new_not']+=oe and not ne
            label=('L' if flip else 'R')+str(pose)
            if ne:groups[label]+=1
            if ne and oe:
                contexts=[label]
                if v(p,'MonsterX',i)<=8:contexts.append('left-door')
                if v(p,'MonsterX',i)>=88:contexts.append('right-door')
                if v(p,'Swing'):contexts.append('axe-contention')
                if v(p,'HP',0) and v(p,'HP',1):contexts.append('two-monsters')
                if any(np.any(a[y:y+12,x:x+8]==198) for _ in [0]):contexts.append('vine-overlap')
                for k in contexts:
                    C['matched_exact_'+k]+=1
                    if k not in examples:
                        examples[k]=n
                        im=np.concatenate([a[:240],b[:240]],axis=1)
                        Image.fromarray(pal[im]).resize((1280,480),Image.Resampling.NEAREST).save(B/('paired-'+k+'.png'))
        else:C['no_monster_changed_frames']+=count>0
        C['changed_pixels']+=count;C['outside_p1_pixels']+=outside
        # Fairness witness: logical contact uses 8x12 box, not per-pixel overlap.
        if not v(p,'Dead') and v(r,'Dead')==1:
            gx,gy=v(r,'GirlX'),v(r,'GirlY')
            gp=pts(girl(r),gx,gy)
            for j in (0,1):
                if not v(r,'HP',j):continue
                mx,my=v(r,'MonsterX',j),v(r,'MonsterY',j)
                if abs(gx-mx)<8 and abs(gy-my)<12:
                    fair['logical_contact_actors']+=1
                    overlaps=[]
                    for z in (0,1):overlaps.append(bool(gp&pts(bitmap(z,(v(r,'Tick')>>3)&1,v(r,'ChaseDir',j)==1),mx,my)))
                    fair['old_no_opaque_overlap']+=not overlaps[0];fair['new_no_opaque_overlap']+=not overlaps[1]
                    fair['new_only_no_overlap']+=overlaps[0] and not overlaps[1]
                    if overlaps[0] and not overlaps[1] and 'contact-fairness' not in examples:
                        examples['contact-fairness']=n
                        Image.fromarray(pal[np.concatenate([a[:240],b[:240]],axis=1)]).resize((1280,480),Image.Resampling.NEAREST).save(B/'paired-contact-fairness.png')
        w.writerow([n,'' if i is None else i,pose,flip,x,y,count,outside,oldspan,newspan,int(oe),int(ne),int(same),1])
# Compare real audio-register values and cycles, not just sound routines.
def aud(D):
    return [l for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_AUDIO,')]
au,bu=aud(A),aud(B)
C['audio_register_writes_before']=len(au);C['audio_register_writes_after']=len(bu)
# traces after the fixed input endpoint are outside the matched recording: compare first N frames.
def aud_selected(D):
    out=[];pending=[]
    for l in (D/'tia.log').read_text().splitlines():
        if l.startswith('CABIN_AUDIO,'):pending.append(l)
        if l.startswith('CABIN_FRAME,'):
            n=int(l.split(',')[1])
            if n in ma:out.extend(pending)
            pending=[]
    return out
aa,ab=aud_selected(A),aud_selected(B)
C['matched_audio_writes']=len(aa);C['audio_register_equal']=int(aa==ab)
C['native_pcm_equal']=int((A/'audio-trim.s16').read_bytes()==(B/'audio-trim.s16').read_bytes())
summary={'counts':dict(C),'exact_variants':dict(groups),'fairness':dict(fair),'examples':examples,'limitations':'Matched logical controller samples; P1 bounds are RAM-correlated, not object-ID masks. Contact overlap approximation compares logical post-update poses, not exact collision event pixel read. Natural baseline inputs replayed on candidate, no RAM writes.'}
(B/'paired-summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
assert C['matched_frames']==18000 and C['state_mismatch']==0
assert C['outside_p1_pixels']==C['no_monster_changed_frames']==C['non_black_changes']==0
assert C['lost_correlated_visibility']==0 and C['audio_register_equal']==1
assert set(groups)=={'L0','L1','R0','R1'}
assert all(C['matched_exact_'+k]>0 for k in ('left-door','right-door','axe-contention','two-monsters','vine-overlap'))
