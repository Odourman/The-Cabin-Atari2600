"""C4 actual native TIA audit. No simulated or recolored pixels."""
from pathlib import Path
import csv,gzip,struct,hashlib,json,re,collections
import numpy as np
from PIL import Image
import sys
D=Path(sys.argv[1] if len(sys.argv)>1 else 'stella-evidence')
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path('fullgame/build/bank3.sym').read_text(),re.M)}
T={int(n):(int(sc),bytes.fromhex(h)) for _,n,sc,h in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
manifest={int(r['frame']):r for r in csv.DictReader((D/'frame-manifest.csv').open())}
paths=json.loads(Path('fullgame/catalog.json').read_text())['paths']
pal=np.array(json.loads((D/'palette.json').read_text()),np.uint8)
poses=[[0x0c,0x10,0x38,0x14,0x28,0x44],[0x0c,0x10,0x38,0x30,0x18,0x28]]
def trim(a):
    y,x=np.where(a)
    return a[y.min():y.max()+1,x.min():x.max()+1] if len(x) else a
variants={}
for i,pose in enumerate(poses):
    a=np.array([[bool(v&(1<<(7-k))) for k in range(8)] for v in pose for _ in range(2)])
    for d,mask in [('R',a),('L',a[:,::-1])]:
        z=trim(mask); variants[(z.shape,z.tobytes())]=(d,i)
assert len(variants)==4
def v(r,k,i=0):return r[S[k]+i]
def coords(r):return tuple(v(r,k) for k in ('GirlX','GirlY','XFrac','YFrac'))
counts=collections.Counter(); byx=collections.Counter(); recent=collections.deque(maxlen=32); best={}; bestscore={}; witness={}; samples={}; prevsample=None; prevcyc=None
def savegif(seq,name):
    imgs=[Image.fromarray(pal[q[1]]).resize((160,88),Image.Resampling.NEAREST) for q in seq]
    t=[round(i*131/7850*100)*10 for i in range(len(imgs)+1)]
    imgs[0].save(D/name,save_all=True,append_images=imgs[1:],duration=[b-a for a,b in zip(t,t[1:])],loop=0,disposal=2,optimize=False)
with gzip.open(D/'native-frames.gz','rb') as f,(D/'c4-all-frames.csv').open('w',newline='') as out:
    size=struct.unpack('<I',f.read(4))[0];assert size==51200
    w=csv.writer(out);w.writerow(['frame','scanlines','sha256','result','right_vine_green','right_vine_brown','right_vine_other','left_vine_green','left_vine_brown','left_vine_other','monster_variant','monster_x','monster_y','active_swing','swing_moved','swing_walk','wall_green'])
    for n in range(1,max(manifest)+1):
        idx,cyc,sample=struct.unpack('<QQQ',f.read(24));raw=f.read(size);assert idx==n and len(raw)==size
        if n<min(manifest):prevsample=sample;prevcyc=cyc;continue
        r=T[n][1];p=T[n-1][1];sc=T[n][0];m=manifest[n];h=hashlib.sha256(raw).hexdigest()
        assert sc==262 and m['pixel_sha256']==h and int(m['cpu_cycles'])==cyc and int(m['audio_samples'])==sample and int(m['samples_this_frame'])==sample-prevsample and cyc>prevcyc
        prevsample=sample;prevcyc=cyc
        a=np.frombuffer(raw,np.uint8).reshape(320,160);field=a[78:178];result=v(p,'Dead')>=72; green=brown=other=lg=lb=lo=wg=0; variant=None; left=top=''
        active=not v(r,'Dead') and not v(p,'Dead') and v(r,'Tick')==(v(p,'Tick')+1)%256 and bool(v(r,'Swing'))
        moved=bool(active and coords(r)!=coords(p));walk=bool(active and v(r,'Walk'))
        counts['active_swing']+=active;counts['swing_moved']+=moved;counts['swing_walk']+=walk
        if not result:
            counts['cabin_frames']+=1
            for o in (0,1):
                for x,y in paths[v(r,'Base',o)//16][:v(r,'Length',o)]:
                    if not 2<=y<=10 or not (x>=20 or x<=4):continue
                    pixels=field[y*8+1:y*8+8:2,28+x*4:32+x*4]
                    g=int((pixels==198).sum());b=int((pixels==36).sum());q=pixels.size-g-b
                    if x>=20:
                        green+=g;brown+=b;other+=q
                        for xx in range(4):
                            for c in pixels[:,xx]:byx[28+x*4+xx,int(c)]+=1
                        if x>=22 and g and (x not in witness or g>witness[x][0]):
                            witness[x]=(g,n,a[:240].copy(),(x,y))
                    else:lg+=g;lb+=b;lo+=q
            # Green must not leak into structural wall; vines end at x123.
            wg=int((field[:,132:]==198).sum());counts['wall_green']+=wg
            # Black is also structural background: correlate with preceding RAM
            # and the full expected asymmetric bitmap in each active actor's bounding box.
            mask=np.zeros_like(field,dtype=bool)
            candidates=[]
            for i in (0,1):
                if not v(p,'HP',i):continue
                px=31+v(p,'MonsterX',i);py=v(p,'MonsterY',i)+1
                pose=(v(p,'Tick')>>3)&1
                d='L' if v(p,'ChaseDir',i)==1 else 'R'
                bitmap=np.array([[bool(z&(1<<(7-k))) for k in range(8)] for z in poses[pose] for _ in range(2)])
                if d=='L':bitmap=bitmap[:,::-1]
                for dy in (-1,0,1):
                    for dx in (-1,0,1):
                        x,y=px+dx,py+dy
                        if x<0 or x+8>160 or y<0 or y+12>100:continue
                        patch=field[y:y+12,x:x+8]
                        black=patch==0
                        hit=int((black&bitmap).sum());extra=int((black&~bitmap).sum())
                        if hit==int(bitmap.sum()) and extra==0:
                            candidates.append((hit,i,x,y,bitmap))
            if candidates:
                _,i,x,y,bm=max(candidates,key=lambda q:q[0])
                mask[y:y+12,x:x+8]=bm
                counts['position_exact']+=1
                counts['near_left_door']+=v(p,'MonsterX',i)<=8
                counts['near_right_door']+=v(p,'MonsterX',i)>=88
                counts['double_monsters']+=bool(v(p,'HP',0) and v(p,'HP',1))
                counts['swing_contention']+=bool(v(p,'Swing'))
                counts['over_vine']+=any(x<28+4*vx+4 and x+8>28+4*vx and y<vy*8+8 and y+12>vy*8 for o in (0,1) for vx,vy in paths[v(r,'Base',o)//16][:v(r,'Length',o)])
            yy,xx=np.where(mask)
            if len(xx):
                left,right,top,bottom=map(int,(xx.min(),xx.max(),yy.min(),yy.max()))
                z=mask[top:bottom+1,left:right+1];variant=variants.get((z.shape,z.tobytes()))
                counts['monster_visible']+=1;counts['monster_span_over12']+=bottom-top+1>12 # exact-mask subset only; not a new seam audit
                if variant:
                    d,pose=variant;counts[d+str(pose)+'_exact']+=1
                    cx=(left+right)//2;cy=(top+bottom)//2+78
                    if 10<=cx<=150 and 11<=cy<=229:
                        crop=a[cy-11:cy+11,cx-10:cx+10].copy()
                        samples.setdefault(d+str(pose),(n,crop))
                        live=[i for i in (0,1) if v(p,'HP',i)]
                        if len(live)==1 and not v(p,'Swing') and not v(p,'Dead') and 8<=top and bottom<=91:
                            i=live[0];ch=v(p,'ChaseDir',i)
                            if ch in (0,1):
                                counts['horizontal_exact']+=1;counts['wrong_facing']+=(d!=('L' if ch==1 else 'R'))
                            if ch in (0,1) and d==('L' if ch==1 else 'R'):
                                if recent and (recent[-1][0]!=n-1 or recent[-1][2]!=d):recent.clear()
                                recent.append((n,crop,d,pose,left,top))
                                if len(recent)==32:
                                    seq=list(recent);delta=seq[-1][4]-seq[0][4];moves=len({q[4] for q in seq})
                                    score=100*sum(q[3]!=z[3] for q,z in zip(seq,seq[1:]))+moves
                                    if len({q[3] for q in seq})==2 and moves>=3 and (delta>0 if d=='R' else delta<0) and score>bestscore.get(d,-1):
                                        best[d]=seq;bestscore[d]=score
                            else:recent.clear()
                        else:recent.clear()
                    else:recent.clear()
                else:recent.clear()
            else:recent.clear()
        else:counts['result_frames']+=1;recent.clear()
        counts['frames']+=1
        for key,value in [('right_green',green),('right_brown',brown),('right_other',other),('left_green',lg),('left_brown',lb),('left_other',lo)]:counts[key]+=value
        w.writerow([n,sc,h,int(result),green,brown,other,lg,lb,lo,'' if variant is None else variant[0]+str(variant[1]),left,top,int(active),int(moved),int(walk),wg])
for x,(g,n,img,cell) in witness.items():
    Image.fromarray(pal[img]).resize((640,480),Image.Resampling.NEAREST).save(D/f'vine-x{x}-frame{n}.png')
for d,seq in best.items():savegif(seq,f'monster-{d}-actual.gif')
if set(best)=={'R','L'}:savegif(best['R']+best['L'],'monster-both-directions-actual.gif')
summary={'counts':dict(counts),'right_pixel_colors':{str(x):{str(c):k for (xx,c),k in byx.items() if xx==x} for x in range(108,124)},'witnesses':{str(x):{'frame':n,'cell':cell,'green':g} for x,(g,n,img,cell) in witness.items()},'clips':{d:{'first':seq[0][0],'last':seq[-1][0],'source_frames':len(seq),'horizontal_delta':seq[-1][4]-seq[0][4]} for d,seq in best.items()}}
(D/'c4-native-audit.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
# Strict gates: both far-right cells observed, no brown vine pixels, no green wall,
# exact native sprites in both directions and both gait phases, ordinary motion lock.
assert set(witness)=={22,23},'insufficient right-edge coverage'
assert counts['right_brown']==counts['left_brown']==counts['wall_green']==0, 'color regression'
assert counts['swing_moved']==counts['swing_walk']==0
assert all(counts[d+str(p)+'_exact']>0 for d in ('R','L') for p in (0,1))
assert counts['horizontal_exact']>0 and counts['wrong_facing']==0
assert counts['position_exact']>0 and counts['near_left_door']>0 and counts['near_right_door']>0 and counts['double_monsters']>0 and counts['swing_contention']>0 and counts['over_vine']>0
assert set(best)=={'R','L'}, 'insufficient continuous gait witnesses'
