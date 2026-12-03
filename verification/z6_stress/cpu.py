"""Independent CPU oracle on actual 6502 code; not TIA nor natural video.
Initial seed via modeled timer input; directed writes only in fixture mode."""
import sys,os,json,random,collections,hashlib
from pathlib import Path
from policy import choose
p=Path('development/r5/directed.py').resolve()
ns={'__file__':str(p)}
exec(p.read_text().split('# All length classes, persistent damage, reset and hit-only sound.')[0],ns)
M,S,rom,paths=ns['Mem'],ns['S'],ns['rom'],ns['paths']
from py65.devices.mpu6502 import MPU
assert hashlib.sha256(b''.join(rom)).hexdigest()=='f1b5b9db5010ef62dc71b0e7864cc9458bc5041e0c629577d9ebf35f4eed9e4c'
def step(m):
    m.bank=3;c=MPU(memory=m,pc=S[3]['Game']);c.sp=255
    snap={};hooks={S[3][name]:name for name in ('MoveGirl','MonsterStep','DoorTouch','Contact','FireSampled')}
    while not(m.bank==3 and c.pc==S[3]['WaitOver']):
        if m.bank==3 and c.pc in hooks:snap[hooks[c.pc]]=bytes(m.m[128:256])
        c.step()
        assert c.processorCycles<15000
    assert c.sp==255
    return snap,c.processorCycles
def at(r,k,i=0):return r[S[3][k]-128+i]
# Exact Z5/A2 references reconstructed from the six/ten sprite-byte delta and hash-gated.
from functools import lru_cache
cfg=json.loads(Path('fullgame/monster_size.json').read_text())
H,SC=cfg['height'],cfg['scale'];L,R=cfg['opaque_bounds']
poses=json.loads(Path('development/zombie/poses.json').read_text())
roms={'Z6':b''.join(rom)}
for name,want in [('Z5','4b28535aae5b05d6158b5964c83e2f3bdddb791217b24dd5851774876b978ef1'),('A2','b25a51763ea327c283b86261545b18e341b179a0b59087a3da99924a2249a99d')]:
    b=bytearray(roms['Z6'])
    for off,p in zip([0x6c3,0x727],poses[name]):
        b[off:off+16]=bytes(int(x,16) for x in p for _ in range(2))
    assert hashlib.sha256(b).hexdigest()==want,(name,hashlib.sha256(b).hexdigest())
    roms[name]=bytes(b)
def rect(gx,gy,mx,my):return gx<mx+R+1 and gx+8>mx+L and gy<my+H and gy+12>my
@lru_cache(maxsize=4096)
def projected(name,gp,gf,mp,mf,gx,gy,mx,my,raster):
    # Pose and position sampled at actual Contact; optional renderer phase sampling, not current displayed frame.
    def points(p,flip,x,y,scale,h):
        k=S[0]['Sprite'+str(p)]-0xf000
        a=roms[name][k:k+h];res=set();sampled=raster and scale>1
        for line in (range(100) if sampled else range(y,y+h)):
            src=(39 if line in (41,42) else (line-1)//2*2+1) if sampled else line
            if (sampled and line==0) or not 0<=src-y<h:continue
            for col in range(8):
                if a[src-y]&(128>>(7-col if flip else col)):
                    for dx in range(scale):res.add((x+scale-1+col*scale+dx,line))
        return res
    a=points(gp,gf,gx,gy,1,12);b=points(mp,mf,mx,my,SC,H)
    return min((max(abs(x-u),abs(y-v)) for x,y in a for u,v in b),default=999)
def gap(r,i,name,raster=False):
    gp=1+((at(r,'Tick')>>3)&1) if at(r,'Walk') else 0
    return projected(name,gp,bool(at(r,'Facing')&8),5+((at(r,'Tick')>>3)&1),at(r,'ChaseDir',i)==1,at(r,'GirlX'),at(r,'GirlY'),at(r,'MonsterX',i),at(r,'MonsterY',i),raster)
def fixture():
    out=[]
    for diff in ('A','B'):
        for minute in list(range(14))+[99]:
            hp=collections.Counter();speed=collections.Counter();wait=collections.defaultdict(collections.Counter)
            for seed in range(1,256):
                m=M();m.m[0x282]=0xff if diff=='A' else 0xbf
                m.set('Rand',seed);m.set('MinBin',minute)
                m.call('EnterMonster',x=0,bank=3)
                assert 1<=m.get('HP')<=5 and 90+8*min(minute,12)<=m.get('Speed')<=153+8*min(minute,12)
                hp[m.get('HP')]+=1;speed[m.get('Speed')]+=1
                for opened in (0,1):
                    m.set('Rand',seed);m.set('DoorOpen',opened)
                    m.call('SetDoorWait',x=0,bank=3)
                    val=m.get('DoorTimer')
                    lo=(4 if diff=='A' else 6) if opened else (12 if diff=='A' else 14)
                    assert lo<=val<=lo+(7 if opened else 15),(diff,minute,seed,opened,val,lo)
                    wait[opened][val]+=1
            out.append(dict(difficulty=diff,minute=minute,hp=dict(hp),speed=dict(speed),wait=dict(wait)))
    for i in (0,1):
        for live in (0,1):
            for timer in range(256):
                m=M();m.set('GirlX',96*i);m.set('GirlY',44);m.set('DoorOpen',1,i);m.set('HP',live,i);m.set('DoorTimer',timer,i)
                m.call('DoorTouch',bank=3)
                assert m.get('DoorOpen',i)==0 and m.get('DoorTimer',i)==(timer if live else min(255,timer+10))
                m.call('DoorTouch',bank=3);assert m.get('DoorTimer',i)==(timer if live else min(255,timer+10))
    m=M();m.set('MinBin',99);m.set('SecBin',59);m.set('FrameCnt',59);m.call('ClockTick',bank=3);assert (m.get('MinBin'),m.get('SecBin'))==(99,59)
    Path('evidence/fixtures.json').write_text(json.dumps(out,indent=2));print('minute fixtures',len(out),'closure saturation cases',1024)
def campaign():
    profile=os.environ['PROFILE'];diff=os.environ['DIFFICULTY'];results=[]
    for seed in (17,43,91,137,211):
        rng=random.Random(seed);m=M();m.m[0x282]=0xff if diff=='A' else 0xbf;m.m[0x284]=seed
        step(m);stats=collections.Counter();rounds=[];witness=[];spawns=[];roundstart=0;dead_age=0;last=0
        for f in range(18000):
            growth_before=m.get('Growth');cuts_before=m.get('Cuts');rank_before=m.get('VineHits')
            m.phase('Logic',1,'AfterLogic',0)
            before=bytes(m.m[128:256]);dead=m.get('Dead')
            if dead:
                dead_age+=1
                j,fire=15,False
                if dead_age>=80:m.m[0x282]&=254
            else:
                dead_age=0;m.m[0x282]|=1
                j,fire=choose(m.get,paths,profile,f,rng)
                if profile=='evasion' and f%120<12: j=rng.choice([5,6,9,10])
            m.m[0x280]=(j<<4)|15;m.m[12]=0 if fire else 128
            snap,cyc=step(m);after=bytes(m.m[128:256]);stats['frames']+=1
            stats['max_game_cycles']=max(cyc,stats['max_game_cycles'])
            if dead:
                if not m.get('Dead'):stats['reset']+=1;roundstart=f+1
                if at(before,'Dead')==71:
                    off=2 if at(after,'RunMode')&64 else 0
                    k=S[3]['BestNormalMin']-128;want=list(before[k:k+4])
                    if not at(after,'RunMode')&128:want[off:off+2]=max(tuple(want[off:off+2]),(at(after,'MinBin'),at(after,'SecBin')))
                    assert list(after[k:k+4])==want;stats['record_checks']+=1
                continue
            stats['active']+=1
            assert bool(m.get('RunMode')&64)==(diff=='A')
            assert m.get('GirlX')<=96 and m.get('GirlY')<=88
            assert all(m.get('HP',i)<=5 and m.get('MonsterX',i)<=cfg['max_x'] and m.get('MonsterY',i)<=cfg['max_y'] for i in (0,1))
            stats['occupancy_'+str(sum(m.get('HP',i)>0 for i in (0,1)))]+=1
            age=60*m.get('MinBin')+m.get('SecBin');stats['max_seconds']=max(age,stats['max_seconds'])
            if fire or at(before,'Swing')>1:
                assert all(at(before,k)==at(after,k) for k in ('GirlX','GirlY','XFrac','YFrac')) and not m.get('Walk')
                stats['fire_lock']+=1
            pre=snap.get('MonsterStep');touch=snap.get('DoorTouch');contact=snap.get('Contact')
            if pre and touch and contact:
                actor=at(pre,'Actor')
                for i in (0,1):
                    old=at(pre,'HP',i);new=at(touch,'HP',i);t=at(pre,'DoorTimer',i)
                    if old or i!=actor:
                        assert at(touch,'DoorTimer',i)==t
                    else:
                        dec=int((at(pre,'Tick')&31)==actor)
                        assert at(touch,'DoorTimer',i)==(t-dec)%256
                    if not old and new:
                        stats['spawn']+=1
                        spawns.append([f,i,at(touch,'MinBin'),new,at(touch,'Speed',i)])
                    if at(touch,'DoorOpen',i) and not at(contact,'DoorOpen',i):
                        stats['close']+=1
                        assert at(contact,'DoorTimer',i)==(at(touch,'DoorTimer',i) if new else min(255,at(touch,'DoorTimer',i)+10))
                    if at(contact,'HP',i) and not at(after,'HP',i):
                        stats['kill']+=1
                        low=(4 if diff=='A' else 6) if at(after,'DoorOpen',i) else (12 if diff=='A' else 14)
                        assert low<=at(after,'DoorTimer',i)<=low+(7 if at(after,'DoorOpen',i) else 15),(seed,f,diff,i,low,at(after,'DoorTimer',i),contact.hex(),after.hex())
                lethal=[i for i in (0,1) if at(contact,'HP',i) and rect(at(contact,'GirlX'),at(contact,'GirlY'),at(contact,'MonsterX',i),at(contact,'MonsterY',i))]
                assert bool(lethal)==bool(m.get('Dead'))
                if lethal:
                    rounds.append(age);stats['deaths']+=1
                    witness.append(dict(frame=f,joy=j,fire=fire,actors=lethal,mask_gaps=[dict(actor=i,ideal={name:gap(contact,i,name) for name in roms},sampled={name:gap(contact,i,name,True) for name in roms}) for i in lethal],before=before.hex(),move=snap['MoveGirl'].hex(),monster=pre.hex(),contact=contact.hex(),after=after.hex()))
            stats['growth']+=(at(after,'Growth')-growth_before)%256
            stats['cuts']+=(at(after,'Cuts')-cuts_before)%256
            stats['rank_hits']+=(at(after,'VineHits')-rank_before)%256
        results.append(dict(seed=seed,profile=profile,difficulty=diff,stats=dict(stats),completed_round_seconds=rounds,censored_final_seconds=(None if m.get('Dead') else 60*m.get('MinBin')+m.get('SecBin')),spawn_events=spawns,contact_witnesses=witness))
        print(profile,diff,seed,dict(stats),flush=True)
        Path('evidence/cpu-results.json').write_text(json.dumps(results))
if __name__=='__main__':
    Path('evidence').mkdir(exist_ok=True)
    (fixture if '--fixtures' in sys.argv else campaign)()
