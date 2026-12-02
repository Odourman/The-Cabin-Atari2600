"""Actual Stella hardware P1 mask audit, before/after matched directed states.
The P1 mask is instrumented from Stella Player::isOn, not inferred from black pixels.
Verify original raster sampling explicitly; distinguish inherited hinge reuse."""
from pathlib import Path
import gzip,struct,hashlib,csv,json,sys,re,itertools,collections
import numpy as np
from PIL import Image
D=Path(sys.argv[1]);F=Path(sys.argv[2]);before=Path(sys.argv[3])
fixtures=json.loads((F/'fixtures.json').read_text())
cfg=json.loads((D/'monster_size.json').read_text());H=cfg['height'];scale=cfg['scale']
base_cfg=before/'monster_size.json'
base_shape=json.loads(base_cfg.read_text()) if '--same-geometry' in sys.argv else {'height':12,'scale':1}
base=(before/'TheCabin_NTSC_F6.bin').read_bytes();rom=(D/'TheCabin_NTSC_F6.bin').read_bytes()
pal=np.array(json.loads((D/'palette.json').read_text()),np.uint8)
def syms(d):return {m[1]:int(m[2],16)-0xf000 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(d/'bank0.sym').read_text(),re.M)}
def streams(d):
    a=gzip.open(d/'native-frames.gz','rb');b=gzip.open(d/'p1-mask.gz','rb')
    sz=struct.unpack('<I',a.read(4))[0];assert sz==51200
    while True:
        t=a.read(24);u=b.read(8)
        if not t:
            assert not u;return
        assert len(t)==24 and len(u)==8
        n,c,s=struct.unpack('<QQQ',t);assert n==struct.unpack('<Q',u)[0]
        raw=a.read(sz);mask=b.read(sz);assert len(raw)==len(mask)==sz
        yield n,np.frombuffer(raw,np.uint8).reshape(320,160),np.frombuffer(mask,np.uint8).reshape(320,160).astype(bool)
def expect(r,sym,f,h,sc):
    x,y=f['x']+31+sc-1,f['y'];off=sym['Sprite'+str(5+f['pose'])]
    q=r[off:off+h];bm=np.array([[bool(v&(128>>i)) for i in range(8)] for v in q])
    if f['flip']:bm=bm[:,::-1]
    bm=np.repeat(bm,sc,axis=1)
    target=np.zeros((320,160),bool);ideal=target.copy()
    # Existing delayed P1 writes sample odd rows, transferred on GRP0.
    # Right hinge at y40 intentionally reuses previous row 39 for y41/42.
    for line in range(100):
        src=(line-1)//2*2+1
        if line in (41,42):src=39
        i=src-y
        if line and 0<=i<h:target[78+line,x:x+8*sc]=bm[i]
        j=line-y
        if 0<=j<h:ideal[78+line,x:x+8*sc]=bm[j]
    return target,ideal
C=collections.Counter();groups=collections.Counter();witness={};bs,cs=syms(before),syms(D)
B={int(f['frame']):f for f in fixtures}
with (D/'size-fixture-frames.csv').open('w',newline='') as fo:
    w=csv.writer(fo);w.writerow(['frame','kind','x','y','pose','flip','doors','old_mask_bad','new_mask_bad','outside_p1_diff','old_pixels','new_pixels','old_height','new_height'])
    for ar,br in itertools.zip_longest(streams(before),streams(D)):
        assert ar and br and ar[0]==br[0]
        n,a,am=ar;_,b,bm=br
        if n not in B:continue
        f=B[n];C['matched_fixture_frames']+=1;groups[f['kind']]+=1
        outside=int(((a!=b)&~(am|bm)).sum())
        C['outside_p1_pixel_diff']+=outside
        C['p1_outside_floor']+=int(bm[:78].sum()+bm[178:].sum()+bm[78:178,:28].sum()+bm[78:178,132:].sum()) if f['kind']!='axe' else 0
        if f['kind']=='axe':
            oldbad=newbad=0;C['axe_mask_diff']+=int((am!=bm).sum())
        else:
            exp,ideal=expect(base,bs,f,base_shape['height'],base_shape['scale']);exq,iq=expect(rom,cs,f,H,scale)
            oldbad=int((am!=exp).sum());newbad=int((bm!=exq).sum())
            C['baseline_mask_mismatch_pixels']+=oldbad;C['candidate_mask_mismatch_pixels']+=newbad
            C['baseline_mask_mismatch_frames']+=oldbad>0;C['candidate_mask_mismatch_frames']+=newbad>0
            C['new_only_mismatch_frames']+=newbad>0 and oldbad==0
            C['baseline_ideal_diff_frames']+=bool((am!=ideal).any());C['candidate_ideal_diff_frames']+=bool((bm!=iq).any())
            C['lost_monster_visibility']+=bool(am.any() and not bm.any())
            C['new_monster_pixels']+=int(bm.sum())
            C['non_black_unoccluded']+=int((bm&~np.isin(b,[0,30])).sum())
        yy,xx=np.where(am);zz,ww=np.where(bm)
        oh=int(yy.max()-yy.min()+1) if len(yy) else 0;nh=int(zz.max()-zz.min()+1) if len(zz) else 0
        C['max_observed_height']=max(C['max_observed_height'],nh) if f['kind']!='axe' else C['max_observed_height']
        if f['kind']=='single' and f['y']==cfg['config']['MON_SPAWN_Y'] and f['x'] in (0,cfg['max_x']) and f['pose']==0 and f['doors']==3:
            label=f"door-{f['x']}-{f['flip']}"
        elif oldbad or newbad or outside:label='first-mismatch'
        else:label=''
        if label and label not in witness:
            witness[label]=n
            Image.fromarray(pal[np.concatenate([a[:240],b[:240]],axis=1)]).resize((1280,480),Image.Resampling.NEAREST).save(D/('size-'+label+'.png'))
        w.writerow([n,f['kind'],f['x'],f['y'],f['pose'],f['flip'],f['doors'],oldbad,newbad,outside,int(am.sum()),int(bm.sum()),oh,nh])
summary=dict(counts=dict(C),contexts=dict(groups),witnesses=witness,config=cfg,oracle='P1 actual isOn mask, with paired odd-row VDELP1 sampling and known right-hinge row39 reuse. No RAM injection in natural gameplay.')
(D/'size-fixture-summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
assert C['matched_fixture_frames']==len(fixtures)
assert C['outside_p1_pixel_diff']==C['axe_mask_diff']==C['p1_outside_floor']==C['lost_monster_visibility']==C['non_black_unoccluded']==0
assert C['candidate_mask_mismatch_pixels']==0 and C['baseline_mask_mismatch_pixels']==0
