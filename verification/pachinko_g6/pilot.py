"""Bounded Pachinko pilot on exact G6; 6502 phase model, NOT native timing.
Blind policies take frame/seed only; diagnostics may read RAM. Fixed seed and budget.
Stop each trajectory on first observed hard invariant failure; preserve complete prefix.
"""
from pathlib import Path
import os,json,hashlib,random,collections,csv,sys
from itertools import product
p=Path('development/r5/z7_phase.py').resolve();ns={'__file__':str(p)}
exec(p.read_text().split('for mode in (0,64,128,192):')[0],ns)
M,S,frame,setvine,paths=ns['Mem'],ns['S'],ns['frame'],ns['setvine'],ns['paths']
assert hashlib.sha256(b''.join(ns['rom'])).hexdigest()=='e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796'
E=Path('evidence/pachinko');E.mkdir(parents=True,exist_ok=True)
DIR=[15,7,11,13,14,5,6,9,10];XY=[(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
AX=[8,-8,0,0,6,6,-6,-6];AY=[2,2,12,-8,10,-6,10,-6];AM={j:a for a,j in enumerate(DIR[1:])}
def blind(kind,n,seed):
    # Keyed RNG makes paired action choices independent of actual state.
    rng=random.Random(seed*1000003+n//(8 if kind=='switchback' else 24))
    j=rng.choice(DIR)
    if kind=='idle':return 15,False
    if kind=='hold':return j,n%120<90
    if kind=='switchback':return j,n%7<3
    return j,n%20<3
def rect(x,y,w,h,a,b,c,d):return x<a+c and x+w>a and y<b+d and y+h>b
def diagnostic(m,family,arm,n,seed):
    x,y=m.get('GirlX'),m.get('GirlY');ms=[(m.get('MonsterX',i)+5,m.get('MonsterY',i),8,16) for i in range(2) if m.get('HP',i)]
    vs=[(a*4,b*8,4,8) for i in range(2) for a,b in paths[m.get('Base',i)//16][:m.get('Length',i)]]
    rng=random.Random(seed*1000003+n);scores=[]
    # Only one scalar behavior parameter changes within each registered pair.
    dw=8 if family=='door' and arm else 0
    vw=40 if family=='vine' and arm else 0
    cw=70 if family!='combat' or arm else 0
    for j,(dx,dy) in zip(DIR,XY):
        xx=max(0,min(96,x+3*dx));yy=max(0,min(88,y+3*dy));a=AM.get(j,m.get('Aim'))
        mh=any(rect(x+AX[a],y+AY[a],8,8,*z) for z in ms)
        vh=any(rect(x+AX[a],y+AY[a],8,8,*z) for z in vs)
        margin=min((max(z[0]-xx-8,xx-z[0]-8,z[1]-yy-12,yy-z[1]-16) for z in ms),default=100)
        door=min((abs(xx-96*i)+abs(yy-44) for i in range(2) if m.get('DoorOpen',i)),default=0)
        s=-.3*(abs(xx-48)+abs(yy-44))-45*max(0,5-margin)-dw*.25*door+cw*mh+vw*vh+rng.random()*.01
        fire=not m.get('Cool') and not m.get('Swing') and (bool(cw and mh) or bool(vw and vh))
        scores.append((s,j,fire))
    return max(scores)[1:]
def state(m):
    return [int(bool(m.get('Dead'))),sum(bool(m.get('HP',i)) for i in (0,1)),m.get('DoorOpen')+2*m.get('DoorOpen',1),int(bool(m.get('Swing'))),int(bool(m.get('Length') and m.get('Length',1) and set(paths[m.get('Base')//16][:m.get('Length')])&set(paths[m.get('Base',1)//16][:m.get('Length',1)]))),sum(bool(not m.get('HP',i) and m.get('Stun',i)) for i in (0,1))]
def invariant(m,vb,ov):
    return (['VB'] if vb>2600 else [])+(['OS'] if ov>2150 else [])+(['stack'] if 256-m.low>11 else [])+(['position'] if m.get('GirlX')>96 or m.get('GirlY')>88 else [])+(['HP'] if any(m.get('HP',i)>5 for i in (0,1)) else [])+(['vine'] if any(m.get('Base',i)//16 not in range(i*8,(i+1)*8) or m.get('Length',i)>len(paths[m.get('Base',i)//16]) for i in (0,1)) else [])
# Observer positive/negative controls: actual checker fails artificial invalid bounds, budget, HP.
m=M();m.phase('Game',3,'WaitOver',3);assert not invariant(m,0,0)
m.set('GirlX',97);assert 'position' in invariant(m,0,0)
m.set('GirlX',48);m.set('HP',6);assert 'HP' in invariant(m,0,0)
assert 'OS' in invariant(m,0,2151) and 'VB' in invariant(m,2601,0)
group=os.environ.get('GROUP','blind');results=[]
spec=[(k,0) for k in ('idle','pulse','hold','switchback')] if group=='blind' else [(k,a) for k in ('door','vine','combat') for a in (0,1)]
for (kind,arm),mode,seed in product(spec,(0,64),(17,43)):
    m=M();m.m[0x282]=191|mode;m.m[0x284]=seed;m.phase('Game',3,'WaitOver',3);m.set('Rand',seed)
    name=f'{group}-{kind}-{arm}-{mode}-{seed}';counts=collections.Counter();edges=collections.Counter();nodes=set();heat=collections.Counter();worst={};errors=[];prev=state(m)
    with (E/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['frame','swcha','swchb','fire','vb','os','ram_before','ram_after','state'])
        for n in range(600):
            # blind restart policy does not inspect state; diagnostic restart policy is separate.
            j,fire=blind(kind,n,seed) if group=='blind' else diagnostic(m,kind,arm,n,seed)
            if group=='diagnostic' and m.get('Dead'):j,fire=15,m.get('Dead')>=72 and n%8>=4
            if group=='blind' and n%180<4:fire=True
            m.m[0x280]=(j<<4)|15;m.m[0x282]=191|mode;m.m[12]=0 if fire else 128
            before=bytes(m.m[128:256]);hp=[m.get('HP',i) for i in (0,1)];d=[m.get('DoorOpen',i) for i in (0,1)];dead=m.get('Dead');cuts=m.get('Cuts');growth=m.get('Growth')
            try:vb,ov=frame(m)
            except Exception as e:
                errors.append(dict(frame=n,error=repr(e),before=before.hex(),input=[m.m[0x280],m.m[0x282],m.m[12]]));break
            after=bytes(m.m[128:256]);q=state(m);counts['frames']+=1;nodes.add(tuple(q));edges[str(prev)+'>'+str(q)]+=1;prev=q
            if not dead and not m.get('Dead'):
                counts['active']+=1;heat[(m.get('GirlX')//8,m.get('GirlY')//8)]+=1
                counts['max_alive']=max(counts['max_alive'],m.get('MinBin')*60+m.get('SecBin'))
            if not dead:
                counts['deaths']+=bool(m.get('Dead'));counts['cuts']+=(m.get('Cuts')-cuts)&255;counts['growth']+=(m.get('Growth')-growth)&255
                for i in (0,1):
                    counts['spawns']+=not hp[i] and bool(m.get('HP',i));counts['kills']+=bool(hp[i]) and not m.get('HP',i);counts['closures']+=bool(d[i]) and not m.get('DoorOpen',i)
            counts['restarts']+=bool(dead) and not m.get('Dead');counts['over2050']+=ov>2050
            counts['two_live']+=q[1]==2;counts['overlap']+=q[4];counts['corpse']+=bool(q[5])
            if ov>counts['max_os']:counts['max_os']=ov;worst=dict(frame=n,before=before.hex(),after=after.hex(),input=[m.m[0x280],m.m[0x282],m.m[12]],vb=vb,os=ov)
            counts['max_vb']=max(counts['max_vb'],vb)
            w.writerow([n,m.m[0x280],m.m[0x282],m.m[12],vb,ov,before.hex(),after.hex(),q])
            fail=invariant(m,vb,ov)
            if fail:errors.append(dict(frame=n,fail=fail,before=before.hex(),after=after.hex(),input=[m.m[0x280],m.m[0x282],m.m[12]],vb=vb,os=ov));break
    z=dict(group=group,profile=kind,arm=arm,mode=mode,seed=seed,counts=dict(counts),nodes=[list(n) for n in sorted(nodes)],edges=dict(edges),heat={str(k):v for k,v in heat.items()},worst=worst,errors=errors)
    results.append(z);(E/'summary.json').write_text(json.dumps(results,indent=2));print('PACHINKO '+json.dumps({k:v for k,v in z.items() if k not in ('nodes','edges','heat')}),flush=True)
# No quiet PASS on failure.
assert not any(z['errors'] for z in results)
