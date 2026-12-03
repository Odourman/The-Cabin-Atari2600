"""Native raw-frame audit for final-fix checkpoints. Frame n renders RAM n-1; Game n yields RAM n."""
from pathlib import Path
import csv,gzip,struct,hashlib,json,re,collections,sys
import numpy as np
from PIL import Image
D=Path(sys.argv[1] if len(sys.argv)>1 else 'stella-evidence')
stage=sys.argv[2] if len(sys.argv)>2 else 'C'
controlled='control' in sys.argv
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
B={m[1]:int(m[2],16)-0xf000 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank0.sym').read_text(),re.M)}
T={int(n):(int(sc),bytes.fromhex(h)) for _,n,sc,h in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
manifest={int(r['frame']):r for r in csv.DictReader((D/'frame-manifest.csv').open())}
paths=json.loads((D/'catalog.json').read_text())['paths']
pal=np.array(json.loads((D/'palette.json').read_text()),np.uint8)
rom=(D/'TheCabin_NTSC_F6.bin').read_bytes()
sizecfg=json.loads((D/'monster_size.json').read_text());H=sizecfg['height'];scale=sizecfg['scale']
def v(r,k,i=0):return r[S[k]+i]
def coords(r):return tuple(v(r,k) for k in ('GirlX','GirlY','XFrac','YFrac'))
def bitmap(i,flip=False):
    a=rom[B['Sprite'+str(i)]:B['Sprite'+str(i)]+(H if i in sizecfg['sprite_ids'] else 12)]
    bm=np.array([[bool(z&(1<<(7-k))) for k in range(8)] for z in a])
    bm=bm[:,::-1] if flip else bm
    return np.repeat(bm,scale,axis=1) if i in sizecfg['sprite_ids'] else bm
def saved(n,a,name):
    Image.fromarray(pal[a[:240]]).resize((640,480),Image.Resampling.NEAREST).save(D/(name+f'-frame{n}.png'))
counts=collections.Counter();states=collections.Counter();trans=collections.Counter();directions=collections.Counter();vinepaths=set();witness={};recent=[];clips={};previous_d=None;prevsample=None;prevcyc=None
rows=list(range(41,48))+list(range(49,56))
leftcols=list(range(8,24));rightcols=list(range(136,148))
# Empirical baseline wall strips taken from four clean C4 BLACK native frames.
# Each 8-line plank row starts with a seam. Two original hinge lines are preserved.
def wall_template(d):
    left=np.zeros((72,28),np.uint8)+42;right=np.zeros((72,28),np.uint8)+42
    for j in range(9):
        lm=[124,60,124,0 if d[0] else 64,0 if d[0] else 64,60,124,60,124][j]
        rm=[15,7,15,0 if d[1] else 1,0 if d[1] else 1,7,15,7,15][j]
        for x in range(7):
            if lm&(1<<x):left[j*8+1:j*8+8,x*4:x*4+4]=36
            if rm&(1<<x):right[j*8+1:j*8+8,x*4:x*4+4]=36
    if d[0]:left[40,24:28]=36
    if d[1]:right[24,:4]=36
    if stage in ('B','C'):left[np.ix_([i-16 for i in rows],leftcols)]=36
    if stage=='C':right[np.ix_([i-16 for i in rows],[i-132 for i in rightcols])]=36
    return left,right
templates={d:wall_template(d) for d in [(0,0),(0,1),(1,0),(1,1)]}
with gzip.open(D/'native-frames.gz','rb') as f,(D/'final-all-frames.csv').open('w',newline='') as out:
    size=struct.unpack('<I',f.read(4))[0];assert size==51200
    w=csv.writer(out);w.writerow(['frame','scanlines','sha256','fire_sampled','aim','swing_before','swing_after','cool','x_before','y_before','xf_before','yf_before','x_after','y_after','xf_after','yf_after','walk','locked','moved','p0_exact','left_open','right_open','left_panel_bad','right_panel_bad','wall_other_bad','green_rank','brown_rank','p1_expected','p1_visible','p1_span'])
    for n in range(1,max(manifest)+1):
        idx,cyc,sample=struct.unpack('<QQQ',f.read(24));raw=f.read(size);assert idx==n and len(raw)==size
        if n<min(manifest):prevsample=sample;prevcyc=cyc;continue
        r=T[n][1];p=T[n-1][1];sc=T[n][0];m=manifest[n];h=hashlib.sha256(raw).hexdigest()
        assert sc==262 and m['pixel_sha256']==h and int(m['cpu_cycles'])==cyc and int(m['audio_samples'])==sample and int(m['samples_this_frame'])==sample-prevsample and cyc>prevcyc
        prevsample=sample;prevcyc=cyc
        a=np.frombuffer(raw,np.uint8).reshape(320,160);field=a[78:178]
        result=v(p,'Dead')>=72;alive=not v(r,'Dead') and not v(p,'Dead')
        advancing=alive and v(r,'Tick')==(v(p,'Tick')+1)%256
        fire=advancing and not bool(v(r,'Input')&128)
        locked=advancing and (fire or v(p,'Swing')>1)
        moved=locked and coords(p)!=coords(r)
        counts['frames']+=1;counts['fire_frames']+=fire;counts['locked_frames']+=locked;counts['lock_moved']+=moved;counts['lock_walk']+=bool(locked and v(r,'Walk'))
        counts['eligible_release_moves']+=bool(advancing and not locked and v(p,'PrevFire') and coords(p)!=coords(r))
        if fire:directions[v(r,'Aim')]+=1
        if locked and fire and not v(r,'Swing'):counts['cooldown_gap_locked']+=1
        d=tuple(p[S['DoorOpen']:S['DoorOpen']+2]);lb=rb=wb=green=brown=0;p0='';p1='';visible=span=0
        if alive:
            x,y=v(p,'GirlX')+31,v(p,'GirlY')
            pose=1+((v(p,'Tick')>>3)&1) if v(p,'Walk') else 0
            bm=bitmap(pose,bool(v(p,'Facing')&8));expected=np.zeros_like(field,dtype=bool);expected[y:y+12,x:x+8]=bm
            p0=int(np.array_equal(field==30,expected));counts['p0_checked']+=1;counts['p0_mismatch']+=not p0
        if not result:
            counts['cabin_frames']+=1;states[d]+=1
            if previous_d is not None and previous_d!=d:trans[(previous_d,d)]+=1
            previous_d=d
            L=field[np.ix_(rows,leftcols)];R=field[np.ix_(rows,rightcols)]
            lb=int((L!=(36 if stage in ('B','C') else 42)).sum());rb=int((R!=(36 if stage=='C' else 42)).sum())
            counts['left_panel_pixels']+=L.size;counts['right_panel_pixels']+=R.size;counts['left_panel_bad']+=lb;counts['right_panel_bad']+=rb
            wl,wr=templates[d]
            # Account only for real inherited hinge-variant pixels and sprite inks.
            al=field[16:88,:28];ar=field[16:88,132:]
            ml=(al!=wl)&~np.isin(al,[0,12,30]);mr=(ar!=wr)&~np.isin(ar,[0,12,30])
            inherited=ml[40,16:24] & (al[40,16:24]==36) & (wl[40,16:24]==42)
            counts['inherited_left_seam_pixels']+=int(inherited.sum())
            ml[40,16:24] &= ~inherited # same brown seam present in frozen before capture
            wb=int(ml.sum()+mr.sum())
            counts['unexplained_wall_pixels']+=wb
            counts['wall_sprite_occlusions']+=int(((al!=wl)&np.isin(al,[0,12,30])).sum()+((ar!=wr)&np.isin(ar,[0,12,30])).sum())
            if d not in witness and lb==rb==wb==0 and np.array_equal(al,wl) and np.array_equal(ar,wr):
                witness[d]=n;saved(n,a,'door-'+''.join(map(str,d)))
            for o in (0,1):
                pid=v(r,'Base',o)//16
                for x,y in paths[pid][:v(r,'Length',o)]:
                    if not 2<=y<=10:continue
                    z=field[y*8+1:y*8+8:2,28+x*4:32+x*4]
                    g=int((z==198).sum());b=int((z==36).sum())
                    green+=g;brown+=b
                    if x>=20 or x<=4:
                        if g:vinepaths.add(pid)
            counts['green_rank']+=green;counts['brown_rank']+=brown
            counts['green_wall']+=int((field[:,132:]==198).sum())
            # Reconstruct the unmodified SelectRender scheduler from preceding RAM.
            md=(v(p,'MonDir')+1)&255;sw=v(p,'Swing')
            if sw and md&1:p1='axe'
            else:
                i=(md>>1 if sw else md)&1
                if not v(p,'HP',i):i^=1
                if v(p,'HP',i):
                    p1='monster'+str(i)
                    x,y=v(p,'MonsterX',i)+31+(scale-1),v(p,'MonsterY',i)
                    region=field[max(0,y-2):min(100,y+H+4),max(28,x):min(132,x+8*scale)]==0
                    yy,xx=np.where(region);visible=int(len(xx)>0);span=int(yy.max()-yy.min()+1) if visible else 0
                    counts['p1_monster_scheduled']+=1;counts['p1_monster_visible']+=visible;counts['p1_span_over_height']+=span>H
                    if span>H and counts['p1_span_over_height']<=3:saved(n,a,'seam-witness')
                    # Exact pattern matches are a subset, not an exhaustive P1 object mask.
                    bm=bitmap(sizecfg['sprite_ids'][sizecfg['gait'][(v(p,'Tick')>>3)&3]],v(p,'ChaseDir',i)==1)
                    if 0<=y<=100-H and x+8*scale<=160:
                        if any(np.array_equal(field[q:q+H,x:x+8*scale]==0,bm) for q in range(max(0,y-1),min(100-H,y+1)+1)):
                            counts['p1_exact']+=1
                elif sw:p1='axe'
            if p1=='axe':counts['p1_axe_scheduled']+=1
        else:counts['result_frames']+=1;previous_d=None
        if advancing and fire:
            if recent and recent[-1][0]!=n-1:recent=[]
            recent.append((n,v(r,'Aim'),coords(r),a[:240].copy()));recent=recent[-42:]
            if len(recent)>=42 and len(set(z[1] for z in recent[-42:]))==1:
                k=recent[-1][1]
                if k not in clips:clips[k]=recent[-42:]
        else:recent=[]
        w.writerow([n,sc,h,int(fire),v(r,'Aim'),v(p,'Swing'),v(r,'Swing'),v(r,'Cool'),*coords(p),*coords(r),v(r,'Walk'),int(locked),int(moved),p0,*d,lb,rb,wb,green,brown,p1,visible,span])
summary=dict(stage=stage,counts=dict(counts),door_states={''.join(map(str,k)):v for k,v in states.items()},door_transitions={str(k):v for k,v in trans.items()},fire_directions=dict(directions),vine_paths_near_sides=sorted(vinepaths),door_witnesses={''.join(map(str,k)):v for k,v in witness.items()},long_hold_clips={str(k):[v[0][0],v[-1][0]] for k,v in clips.items()},controlled=controlled,limitations='P1 mask is RAM-position-correlated, not a hardware object-ID mask. Inherited hinge seam x16..23/y56 permitted; P0 exact live bitmap including facing.')
(D/'final-native-audit.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if stage!='base':
    assert counts['locked_frames']>0 and counts['lock_moved']==counts['lock_walk']==0
    assert counts['p0_checked']>0 and counts['p0_mismatch']==0
    assert counts['left_panel_bad']==counts['right_panel_bad']==counts['brown_rank']==counts['green_wall']==counts['unexplained_wall_pixels']==0
    if not controlled:
        assert len(states)>=2 and len(witness)>=2
else:assert counts['lock_moved']>0
if controlled:
    assert set(directions)==set(range(8)),directions
    assert len(clips)==8,clips.keys()
if stage=='C' and not controlled:
    assert len(manifest)==int(__import__('os').getenv('CABIN_FRAME_COUNT','18000')) and len(states)==len(witness)==4
