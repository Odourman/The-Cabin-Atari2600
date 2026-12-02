"""Exact P1 hardware telemetry for natural gameplay (no fixture injection)."""
import csv,gzip,struct,hashlib,json,re,collections,sys
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(sys.argv[1])
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
B={m[1]:int(m[2],16)-0xf000 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank0.sym').read_text(),re.M)}
T={int(n):(int(sc),bytes.fromhex(h)) for _,n,sc,h in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
manifest={int(r['frame']):r for r in csv.DictReader((D/'frame-manifest.csv').open())}
cfg=json.loads((D/'monster_size.json').read_text());H,SC=cfg['height'],cfg['scale'];MX,MY=cfg['max_x'],cfg['max_y']
rom=(D/'TheCabin_NTSC_F6.bin').read_bytes();pal=np.array(json.loads((D/'palette.json').read_text()),np.uint8)
assert not any(l.startswith('CABIN_FIXTURE,') for l in (D/'tia.log').read_text().splitlines())
def v(r,k,i=0):return r[S[k]+i]
def bitmap(pose,flip):
    q=rom[B['Sprite'+str(5+pose)]:B['Sprite'+str(5+pose)]+H]
    a=np.array([[bool(z&(128>>i)) for i in range(8)] for z in q])
    return np.repeat(a[:,::-1] if flip else a,SC,axis=1)
def gif(seq,name):
    imgs=[Image.fromarray(pal[q[1]]).resize((160,104),Image.Resampling.NEAREST) for q in seq]
    t=[round(i*131/7850*100)*10 for i in range(len(imgs)+1)]
    imgs[0].save(D/name,save_all=True,append_images=imgs[1:],duration=[b-a for a,b in zip(t,t[1:])],loop=0,disposal=2,optimize=False)
c=collections.Counter();recent=collections.deque(maxlen=32);best={};witness={}
with gzip.open(D/'native-frames.gz','rb') as f,gzip.open(D/'p1-mask.gz','rb') as g,(D/'size-p1-natural.csv').open('w',newline='') as fo:
    assert struct.unpack('<I',f.read(4))[0]==51200
    w=csv.writer(fo);w.writerow(['frame','scheduled','x','y','pose','flip','actual_pixels','mask_bad','outside_floor','ideal_bad','scanlines','sha256'])
    for n in range(1,max(manifest)+1):
        idx,cyc,sample=struct.unpack('<QQQ',f.read(24));raw=f.read(51200)
        mi=struct.unpack('<Q',g.read(8))[0];mask=np.frombuffer(g.read(51200),np.uint8).reshape(320,160).astype(bool)
        assert idx==mi==n
        if n not in manifest:continue
        p=T[n-1][1];r=T[n][1];a=np.frombuffer(raw,np.uint8).reshape(320,160);sc=T[n][0]
        assert sc==262 and hashlib.sha256(raw).hexdigest()==manifest[n]['pixel_sha256']
        c['frames']+=1
        actor='result' if v(p,'Dead')>=72 else 'empty';x=y=pose=flip='';bad=outside=idealbad=0
        if actor!='result':
            md=(v(p,'MonDir')+1)&255;sw=v(p,'Swing')
            if sw and md&1:actor='axe'
            else:
                i=(md>>1 if sw else md)&1
                if not v(p,'HP',i):i^=1
                if v(p,'HP',i):actor='monster'
                elif sw:actor='axe'
        if actor=='monster':
            c['monster_scheduled']+=1
            x,y=v(p,'MonsterX',i),v(p,'MonsterY',i);assert x<=MX and y<=MY
            px=x+31+SC-1;pose=(v(p,'Tick')>>3)&1;flip=v(p,'ChaseDir',i)==1
            bm=bitmap(pose,flip);exp=np.zeros((320,160),bool);ideal=exp.copy()
            for line in range(100):
                src=(line-1)//2*2+1
                if line in (41,42):src=39
                if line and 0<=src-y<H:exp[78+line,px:px+8*SC]=bm[src-y]
                if 0<=line-y<H:ideal[78+line,px:px+8*SC]=bm[line-y]
            bad=int((exp!=mask).sum());idealbad=int((ideal!=mask).sum())
            outside=int(mask[:78].sum()+mask[178:].sum()+mask[78:178,:28].sum()+mask[78:178,132:].sum())
            c['mask_bad_pixels']+=bad;c['mask_bad_frames']+=bool(bad);c['inherited_sampling_frames']+=bool(idealbad)
            c['outside_floor']+=outside;c['missing']+=not mask.any()
            c['nonblack_unoccluded']+=int((mask&~np.isin(a,[0,30])).sum())
            d='L' if flip else 'R';c[d+str(pose)]+=1
            c['two_monsters']+=bool(v(p,'HP',0) and v(p,'HP',1));c['swing_contention']+=bool(sw)
            label=d+str(pose)
            if label not in witness:
                witness[label]=n;Image.fromarray(pal[a[:240]]).resize((640,480),Image.Resampling.NEAREST).save(D/f'size-{label}-frame{n}.png')
            cx=px+4*SC;cy=y+78+H//2
            if not bad and not v(p,'Dead') and not sw and v(p,'ChaseDir',i) in (0,1) and 10<=cx<=150 and 13<=cy<=227:
                crop=a[cy-13:cy+13,cx-10:cx+10].copy()
                if recent and (recent[-1][0]!=n-1 or recent[-1][2]!=d or recent[-1][5]!=i):recent.clear()
                recent.append((n,crop,d,pose,x,i))
                if len(recent)==32 and len({q[3] for q in recent})==2:
                    delta=recent[-1][4]-recent[0][4]
                    if (delta>0 if d=='R' else delta<0) and (d not in best or abs(delta)>abs(best[d][-1][4]-best[d][0][4])):best[d]=list(recent)
            else:recent.clear()
        else:
            c[actor]+=1;recent.clear()
            if actor=='empty':c['empty_p1_pixels']+=int(mask.sum())
        w.writerow([n,actor,x,y,pose,flip,int(mask.sum()),bad,outside,idealbad,sc,manifest[n]['pixel_sha256']])
for d,seq in best.items():gif(seq,f'monster-{d}-actual.gif')
if set(best)=={'R','L'}:gif(best['R']+best['L'],'monster-both-directions-actual.gif')
summary={'counts':dict(c),'witnesses':witness,'clips':{d:[q[0][0],q[-1][0]] for d,q in best.items()},'config':cfg}
(D/'size-natural-p1.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
assert c['frames']==18000 and c['monster_scheduled']>0
assert c['missing']==c['nonblack_unoccluded']==0
# Exact unexpected/missing pixel residuals are separately compared against the frozen A2 capture by zombie_residual.py; no new residual accepted.
assert all(c[d+str(p)]>0 for d in ('R','L') for p in (0,1))
assert c['two_monsters']>0 and c['swing_contention']>0
assert set(best)=={'R','L'},'natural GIF coverage'
