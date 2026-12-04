"""Read-only directed reproduction of recorded native events; exact current Contact and Attack phase.
Also executes sampled full CPU frame at native worst timer observations. Not new natural footage."""
import sys,json,collections,gzip,struct,csv,re
from pathlib import Path
src=Path('verification/cl1_stress/cpu.py').resolve();ns={'__file__':str(src)}
exec(src.read_text().split("profile=os.environ['PROFILE']")[0],ns)
M,S,at,step,classify=ns['M'],ns['S'],ns['at'],ns['step'],ns['classify']
D=Path(sys.argv[1]);T={};A={};pending=[]
for l in (D/'tia.log').read_text().splitlines():
    if l.startswith('CABIN_AUDIO,'):
        _,reg,val,cy=l.split(',');pending.append((reg,int(val),int(cy)))
    elif l.startswith('CABIN_FRAME,'):
        _,n,sc,h=l.split(',');n=int(n);T[n]=bytes.fromhex(h);A[n]=pending;pending=[]
manifest={int(r['frame']) for r in csv.DictReader((D/'frame-manifest.csv').open())}
p1={int(r['frame']):r for r in csv.DictReader((D/'size-p1-natural.csv').open())}
keep=list(range(0x80,0x9b))+[0x99,0xa0,0xa1]+list(range(0xc0,0xe0))+[0xee,0xef]+list(range(0xf0,0xf5))
def persistent(r):return tuple(r[a-128] for a in keep)
def actor_display(p):
    if at(p,'Dead')>=72:return None
    md=(at(p,'MonDir')+1)&255;sw=at(p,'Swing')
    if sw and md&1:return None
    i=(md>>1 if sw else md)&1
    if not at(p,'HP',i):i^=1
    return i if at(p,'HP',i) else None
C=collections.Counter();W=[];bad=[]
for n in sorted(manifest):
    p,r=T[n-1],T[n]
    if at(p,'Dead') or (at(r,'Tick')-at(p,'Tick'))%256!=1:continue
    death=bool(at(r,'Dead'));hit=(at(r,'MonsterHits')-at(p,'MonsterHits'))%256
    if not death and not hit:continue
    m=M();m.m[128:256]=p;m.m[0x282]=255 if at(r,'RunMode')&64 else 191;m.m[0x280]=(at(r,'JoyIndex')<<4)|15;m.m[12]=at(r,'Input')
    m.phase('SelectRender',3,'AfterLogic',0);snap,cyc,cnt=step(m);q=bytes(m.m[128:256])
    if persistent(q)!=persistent(r):
        bad.append(dict(frame=n,kind='state',diff=[(hex(a),q[a-128],r[a-128]) for a in keep if q[a-128]!=r[a-128]],before=p.hex(),native=r.hex(),replayed=q.hex()))
        continue
    phase=snap['Contact' if death else 'Attack'];v=lambda k,i=0:at(phase,k,i)
    hits=[(i,classify(v,i,not death)) for i in (1,0) if v('HP',i)]
    logical=[(i,x) for i,x in hits if x[1] or x[2]]
    if not logical:bad.append(dict(frame=n,kind='oracle',state=phase.hex(),hits=hits));continue
    i,(old,ideal,raster)=logical[0]
    if not death and at(q,'HP',i)>=v('HP',i):bad.append(dict(frame=n,kind='axe_priority',hits=hits));continue
    kind='death' if death else 'hit';C[kind]+=1
    C[kind+'_ideal_only']+=ideal and not raster;C[kind+'_outside_old']+=not old
    birth=not at(p,'HP',i);shown=actor_display(p)==i
    C[kind+'_birth']+=birth;C[kind+'_shown']+=shown;C[kind+'_hidden']+=not birth and not shown
    if death and birth:
        C['birth_closed']+=not at(p,'DoorOpen',i);a=A[n]
        spawn=[j for j,(reg,val,cy) in enumerate(a) if reg=='AUDC1' and val==3];dead=[j for j,(reg,val,cy) in enumerate(a) if reg=='AUDC1' and val==12]
        if spawn and dead and spawn[-1]<dead[-1]:
            lastvol=next((val for reg,val,cy in reversed(a[:spawn[-1]]) if reg=='AUDV1'),None)
            C['birth_sound_overwrite']+=1;C['birth_muted_overwrite']+=lastvol==0
    W.append(dict(frame=n,kind=kind,actor=i,old=old,ideal=ideal,raster=raster,birth=birth,displayed=shown,previous_p1=p1.get(n),before=p.hex(),phase=phase.hex(),after=r.hex(),game_cycles=cyc))
# Native whole-frame max witnesses, replay via calibrated full phase model.
t=json.loads((D/'timer-audit.json').read_text());worst=[]
for k,w in t['worst'].items():
    n=w['frame'];p,r=T[n-1],T[n]
    m=M();m.m[128:256]=p;m.m[0x282]=255 if at(r,'RunMode')&64 else 191;m.m[0x280]=(at(r,'JoyIndex')<<4)|15;m.m[12]=at(r,'Input')
    try:
        vb,ov=ns['ns']['frame'](m)
        worst.append(dict(kind=k,frame=n,model_vb=vb,model_os=ov,actual_vb=w['polls'][0][1],actual_os=w['polls'][1][1],stack=256-m.low,persistent_match=persistent(bytes(m.m[128:256]))==persistent(r),before=p.hex(),input=[m.m[0x280],m.m[0x282],m.m[12]]))
    except AssertionError as e:worst.append(dict(kind=k,frame=n,model_error=str(e),before=p.hex()))
out=dict(counts=dict(C),witnesses=W,replay_mismatches=bad,whole_frame_worst=worst)
Path('evidence').mkdir(exist_ok=True);Path('evidence/native-contact-replay.json').write_text(json.dumps(out,indent=2));print('CL1_CONTACT '+json.dumps(dict(counts=dict(C),mismatches=len(bad),whole_frame_worst=worst)),flush=True)
assert not bad,bad[:2]
