"""Exact Contact phase replay from matched native trace. Directed reconstruction, not new natural play."""
from cpu import *
import re
def persistent(r):
    keys=('Base','Length','Limit','Timer','GirlX','GirlY','PrevFire','Cool','Rand','Tick','Aim','Cuts','Growth','InitFlag','Dead','MinBin','SecBin','FrameCnt','HP','MonsterX','MonsterY','DoorTimer','DoorOpen','Speed','SpeedAcc','Stun','ChaseDir','Knock','XFrac','YFrac','Facing','Walk','Swing','SndA','SndB','VineDamage','VineHits','MonsterHits','SwingAim','BestNormalMin','BestNormalSec','BestExpertMin','BestExpertSec','RunMode')
    double={'Base','Length','Limit','Timer','HP','MonsterX','MonsterY','DoorTimer','DoorOpen','Speed','SpeedAcc','Stun','ChaseDir','Knock','VineDamage'}
    return tuple(at(r,k,i) for k in keys for i in range(2 if k in double else 1))
def state(r):
    return dict(girl=[at(r,k) for k in ('GirlX','GirlY','XFrac','YFrac','Walk','Facing')],monster=[[at(r,k,i) for k in ('MonsterX','MonsterY','HP','ChaseDir','SpeedAcc')] for i in (0,1)],tick=at(r,'Tick'),dead=at(r,'Dead'),time=[at(r,'MinBin'),at(r,'SecBin')])
def raster_gap(r,i,name):
    # Corrected projection: P0 exact contiguous 12 rows, only P1 samples paired rows.
    def pts(p,flip,x,y,scale,h,sampled):
        off=S[0]['Sprite'+str(p)]-0xf000;b=roms[name][off:off+h];res=set()
        for line in (range(100) if sampled else range(y,y+h)):
            src=(39 if line in (41,42) else (line-1)//2*2+1) if sampled else line
            if (sampled and line==0) or not 0<=src-y<h:continue
            for col in range(8):
                if b[src-y]&(128>>(7-col if flip else col)):
                    for dx in range(scale):res.add((x+scale-1+col*scale+dx,line))
        return res
    a=pts(1+((at(r,'Tick')>>3)&1) if at(r,'Walk') else 0,bool(at(r,'Facing')&8),at(r,'GirlX'),at(r,'GirlY'),1,12,False)
    b=pts(5+((at(r,'Tick')>>3)&1),at(r,'ChaseDir',i)==1,at(r,'MonsterX',i),at(r,'MonsterY',i),SC,H,True)
    return min((max(abs(x-u),abs(y-v)) for x,y in a for u,v in b),default=999)
out=[];orig=rom[0]
for path in sys.argv[1:]:
    d=Path(path);T={int(n):bytes.fromhex(h) for _,n,sc,h in (l.split(',') for l in (d/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
    for n,r in T.items():
        if n-1 not in T or not 11<=n<=18010:continue
        p=T[n-1]
        if at(p,'Dead') or not at(r,'Dead'):continue
        joy=at(r,'JoyIndex');fire=at(r,'Input');trials=[]
        for name,bin in roms.items():
            rom[0]=bin[:4096];m=M();m.m[128:256]=p;m.m[0x282]=0xff if at(r,'RunMode')&64 else 0xbf;m.m[0x280]=(joy<<4)|15;m.m[12]=fire
            m.phase('SelectRender',3,'AfterLogic',0);snap,cyc=step(m);q=bytes(m.m[128:256]);contact=snap['Contact']
            lethal=[i for i in (0,1) if at(contact,'HP',i) and rect(at(contact,'GirlX'),at(contact,'GirlY'),at(contact,'MonsterX',i),at(contact,'MonsterY',i))]
            trials.append(dict(name=name,persistent_match=persistent(q)==persistent(r),lethal=lethal,contact=state(contact),after=state(q),mask_gaps={str(i):raster_gap(contact,i,name) for i in lethal},ram=contact.hex()))
        rom[0]=orig;out.append(dict(recording=str(d),frame=n,joy=joy,fire=fire,expected=state(r),before=p.hex(),native_after=r.hex(),trials=trials))
Path('evidence/native-contact-replay.json').write_text(json.dumps(out,indent=2));print('Z6_REPLAY '+json.dumps([{'frame':x['frame'],'trials':[{'name':t['name'],'match':t['persistent_match'],'gaps':t['mask_gaps']} for t in x['trials']]} for x in out]))
assert out and all(t['persistent_match'] and t['lethal'] for x in out for t in x['trials']), 'replay mismatch, inspect persistent state and classify'
