"""Input-driven actual 6502 gameplay, independent bitmap union oracle.
Logical model, not native TIA. No RAM writes after initialization except console inputs."""
import os,sys,json,random,collections,hashlib,gzip,csv
from pathlib import Path
from policy import choose
from py65.devices.mpu6502 import MPU
from functools import lru_cache
p=Path('development/r5/z7_phase.py').resolve();ns={'__file__':str(p)}
exec(p.read_text().split('for mode in (0,64,128,192):')[0],ns)
M,S,rom,paths=ns['Mem'],ns['S'],ns['rom'],ns['paths']
assert hashlib.sha256(b''.join(rom)).hexdigest()=='2dd544bad233ce9dc58ef1341b63f6063b853b7b7c9c849f9d2fb402ff20220b'
def at(r,k,i=0):return r[S[3][k]-128+i]
DX=(8,-8,0,0,6,6,-6,-6);DY=(2,2,12,-8,10,-6,10,-6)
@lru_cache(maxsize=16384)
def rows(p,flip,scale,y,sampled):
    off=S[0]['Sprite'+str(p)]-0xf000;h=16 if scale==2 else 12;z=rom[0][off:off+h];d={}
    for line in (range(100) if sampled else range(y,y+h)):
        src=(39 if line in (41,42) else (line-1)//2*2+1) if sampled else line
        if (sampled and line==0) or not 0<=src-y<h:continue
        bits=sum(1<<(scale*c+i) for c in range(8) if z[src-y]&(128>>(7-c if flip else c)) for i in range(scale))
        if bits:d[line]=bits
    return d
def classify(v,i,axe=False):
    gx,gy=v('GirlX'),v('GirlY');mx,my=v('MonsterX',i),v('MonsterY',i)
    if axe:
        a=v('Aim');gx+=DX[a];gy+=DY[a]
        if gx>103 or gx+7<0 or gy>99 or gy+7<0:return False,False,False
        g={y:255 for y in range(gy,gy+8) if 0<=y<100};h=8
    else:
        p=1+((v('Tick')>>3)&1) if v('Walk') else 0
        g=rows(p,bool(v('Facing')&8),1,gy,False);h=12
    pose=(5,6,12,6)[(v('Tick')>>3)&3];flip=v('ChaseDir',i)==1
    old=gx<mx+13 and gx+8>mx+5 and gy<my+16 and gy+h>my
    if gx+8<=mx+1 or gx>=mx+17 or gy+h<=my-2 or gy>=my+18:return old,False,False
    def over(sampled):
        mm=rows(pose,flip,2,my,sampled);shift=mx+1-gx
        for y,gb in g.items():
            mb=mm.get(y,0)
            if axe:gb &= sum(1<<j for j in range(8) if 0<=gx+j<=103)
            if gb & (mb<<shift if shift>=0 else mb>>-shift):return True
        return False
    return old,over(False),over(True)
def step(m):
    m.bank=3;c=MPU(memory=m,pc=S[3]['Game']);c.sp=255;snap={}
    hooks={S[3][k]:k for k in ('MoveGirl','MonsterStep','CLDoorFast','Contact','FireSampled','Attack','AttackVine')}
    cnt=collections.Counter()
    while not(m.bank==3 and c.pc==S[3]['WaitOver']):
        if m.bank==3 and c.pc in hooks:snap[hooks[c.pc]]=bytes(m.m[128:256])
        if m.bank==1 and c.pc==S[1]['CLBRun']:cnt['body']+=1
        if m.bank==3 and c.pc==S[3]['CLARun']:cnt['axe']+=1
        c.step();assert c.processorCycles<15000
    assert c.sp==255 and 256-m.low<=11
    return snap,c.processorCycles,cnt
profile=os.environ['PROFILE'];diff=os.environ['DIFFICULTY'];long=profile in ('adaptive','longcombat');results=[]
for seed in (tuple(map(int,os.environ.get('EXTENDED_SEEDS','313').split(','))) if long else (17,43,91,137,211)):
    rng=random.Random(seed);m=M();switch=255 if diff=='A' else 191;m.m[0x282]=switch;m.m[0x284]=seed&255
    step(m);stats=collections.Counter();rounds=[];witness=[];spawns=[];worst={};dead_age=0;bad=[]
    with gzip.open(f'evidence/input-{seed}.csv.gz','wt') as f:
        w=csv.writer(f);w.writerow(['frame','swcha','swchb','fire'])
        for n in range(72000 if long else 18000):
            prev=bytes(m.m[128:256]);growth=m.get('Growth');cuts=m.get('Cuts');rh=m.get('VineHits')
            if m.get('Dead')<72:m.phase('SelectRender',3,'AfterLogic',0)
            before=bytes(m.m[128:256]);dead=m.get('Dead')
            m.m[0x282]=switch
            if dead:
                dead_age+=1;j,fire=15,False
                if dead_age>=80:m.m[0x282]&=254
            else:
                dead_age=0;j,fire=choose(m.get,paths,'combat' if profile=='longcombat' else profile,n,rng)
                if profile=='adversarial' and n%997==500:m.m[0x282]&=254
            m.m[0x280]=(j<<4)|15;m.m[12]=0 if fire else 128
            w.writerow([n,m.m[0x280],m.m[0x282],m.m[12]])
            sn,cy,counts=step(m);after=bytes(m.m[128:256]);stats['frames']+=1
            if cy>stats['max_game_cycles']:
                stats['max_game_cycles']=cy;worst=dict(seed=seed,frame=n,ram=prev.hex(),before=before.hex(),joy=m.m[0x280],switch=m.m[0x282],fire=m.m[12],cycles=cy)
            stats['max_stack']=max(stats['max_stack'],256-m.low)
            if dead:
                stats['resets']+=not m.get('Dead')
                if at(before,'Dead')==71 and m.get('Dead'):
                    off=2 if at(after,'RunMode')&64 else 0;k=S[3]['BestNormalMin']-128;want=list(before[k:k+4])
                    if not at(after,'RunMode')&128:want[off:off+2]=max(tuple(want[off:off+2]),(at(after,'MinBin'),at(after,'SecBin')))
                    assert list(after[k:k+4])==want;stats['record_checks']+=1
                continue
            if not all(k in sn for k in ('MoveGirl','MonsterStep','CLDoorFast','Contact')):
                stats['live_resets']+=1;assert not m.get('Dead');continue
            stats['active']+=1;assert bool(m.get('RunMode')&64)==(diff=='A')
            assert m.get('GirlX')<=96 and m.get('GirlY')<=88 and all(m.get('HP',i)<=5 for i in (0,1))
            stats['occupancy_'+str(sum(m.get('HP',i)>0 for i in (0,1)))]+=1
            age=60*m.get('MinBin')+m.get('SecBin');stats['max_seconds']=max(age,stats['max_seconds'])
            if fire or at(before,'Swing')>1:
                assert all(at(before,k)==at(after,k) for k in ('GirlX','GirlY','XFrac','YFrac')) and not m.get('Walk')
                stats['locked']+=1
            contact=sn['Contact'];v=lambda k,i=0:at(contact,k,i)
            hits=[(i,classify(v,i)) for i in (1,0) if v('HP',i)]
            lethal=[(i,q) for i,q in hits if q[1] or q[2]]
            if bool(lethal)!=bool(m.get('Dead')):
                bad.append(dict(frame=n,kind='body',ram=contact.hex(),oracle=hits,after=after.hex()))
            if lethal:
                i,q=lethal[0];stats['deaths']+=1;rounds.append(age);stats['death_ideal_only']+=q[1] and not q[2];stats['death_outside_old']+=not q[0];stats['fatal_birth']+=not at(before,'HP',i)
                witness.append(dict(frame=n,kind='death',actor=i,old=q[0],ideal=q[1],raster=q[2],before=before.hex(),contact=contact.hex(),after=after.hex()))
            if 'Attack' in sn:
                ar=sn['Attack'];va=lambda k,i=0:at(ar,k,i)
                ah=[(i,classify(va,i,True)) for i in (1,0) if va('HP',i)]
                want=[(i,q) for i,q in ah if q[1] or q[2]]
                got=[i for i in (1,0) if at(after,'HP',i)<va('HP',i)]
                if got!=[x[0] for x in want[:1]]:bad.append(dict(frame=n,kind='axe',ram=ar.hex(),oracle=ah,after=after.hex(),got=got))
                if got:
                    i,q=want[0] if want else (got[0],(False,False,False));stats['axe_hits']+=1;stats['axe_ideal_only']+=q[1] and not q[2];stats['axe_outside_old']+=not q[0]
                    witness.append(dict(frame=n,kind='axe',actor=i,old=q[0],ideal=q[1],raster=q[2],contact=ar.hex(),after=after.hex()))
            for i in (0,1):
                old,new=at(before,'HP',i),at(contact,'HP',i)
                if not old and new:stats['spawns']+=1;spawns.append([n,i,at(contact,'MinBin'),new,at(contact,'Speed',i)])
                stats['closes']+=bool(at(sn['CLDoorFast'],'DoorOpen',i) and not at(contact,'DoorOpen',i))
                stats['kills']+=bool(new and not at(after,'HP',i))
            stats['growth']+=(m.get('Growth')-growth)%256;stats['cuts']+=(m.get('Cuts')-cuts)%256;stats['rank_hits']+=(m.get('VineHits')-rh)%256
            stats['four_lookup_vine']+=counts['body']==2 and counts['axe']==2 and 'AttackVine' in sn
            if len(bad)>100:break
    results.append(dict(seed=seed,profile=profile,difficulty=diff,stats=dict(stats),rounds=rounds,witnesses=witness,spawns=spawns,worst=worst,oracle_mismatches=bad))
    Path('evidence/cpu-results.json').write_text(json.dumps(results))
    print('CL1_CPU '+json.dumps(dict(seed=seed,profile=profile,diff=diff,stats=dict(stats),mismatches=len(bad))),flush=True)
    assert not bad,bad[:2]
