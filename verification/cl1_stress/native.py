"""Independent per-frame native integrity, PCM, P1 duty and door/record telemetry."""
import sys,csv,gzip,struct,hashlib,json,re,collections,os
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(sys.argv[1]);N=int(os.environ.get('CABIN_FRAME_COUNT','18000')); S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
def v(r,k,i=0):return r[S[k]+i]
T={int(n):(int(sc),bytes.fromhex(h)) for _,n,sc,h in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
assert not any(l.startswith('CABIN_FIXTURE,') for l in (D/'tia.log').read_text().splitlines())
M={int(r['frame']):r for r in csv.DictReader((D/'frame-manifest.csv').open())};assert list(M)==list(range(11,N+11))
pcm=np.fromfile(D/'audio-trim.s16',dtype='<i2');assert len(pcm)==N*524
assert hashlib.sha256((D/'TheCabin_NTSC_F6.bin').read_bytes()).hexdigest()=='2dd544bad233ce9dc58ef1341b63f6063b853b7b7c9c849f9d2fb402ff20220b'
C=collections.Counter();occ=collections.Counter();mode=collections.Counter();spans=collections.Counter();duty=collections.Counter();gaps=[0,0];mx=[0,0];rounds=[];deaths=[];respawns=[];pending=[None,None];prevcyc=prevsample=None;last=0;off=0;pal=np.array(json.loads((D/'palette.json').read_text()),np.uint8)
with gzip.open(D/'native-frames.gz','rb') as f,gzip.open(D/'p1-mask.gz','rb') as g,(D/'independent-frame-audit.csv').open('w',newline='') as fo:
    assert struct.unpack('<I',f.read(4))[0]==51200
    w=csv.writer(fo);w.writerow(['frame','sha256','scanlines','cycles','samples','peak','rms','mode','alive','seconds','occupancy','scheduled','p1_pixels','span','gap0','gap1','door0','door1','dead'])
    while True:
        h=f.read(24);mh=g.read(8)
        if not h:assert not mh;break
        assert len(h)==24 and len(mh)==8
        n,cyc,sample=struct.unpack('<QQQ',h);assert n==last+1==struct.unpack('<Q',mh)[0];last=n
        raw=f.read(51200);mask=g.read(51200);assert len(raw)==len(mask)==51200
        if n not in M:prevcyc=cyc;prevsample=sample;continue
        row=M[n];digest=hashlib.sha256(raw).hexdigest();assert digest==row['pixel_sha256'] and cyc==int(row['cpu_cycles']) and sample==int(row['audio_samples'])
        assert cyc>prevcyc and sample-prevsample==524 and T[n][0]==262
        prevcyc=cyc;prevsample=sample
        p=T[n-1][1];r=T[n][1];a=np.frombuffer(raw,np.uint8).reshape(320,160);m=np.frombuffer(mask,np.uint8).reshape(320,160)
        assert np.all(m<=1);y,x=np.where(m);span=int(y.max()-y.min()+1) if len(y) else 0
        z=pcm[off:off+524].astype(np.int32);off+=524;peak=int(np.max(np.abs(z)));rms=float(np.sqrt(np.mean(z.astype(float)**2)))
        C['frames']+=1;C['clipped']+=int(np.sum((z==-32768)|(z==32767)));C['silent_frames']+=not np.any(z);C['peak']=max(C['peak'],peak)
        scheduled='result' if v(p,'Dead')>=72 else 'empty'
        if scheduled!='result':
            md=(v(p,'MonDir')+1)&255;sw=v(p,'Swing')
            if sw and md&1:scheduled='axe'
            else:
                i=(md>>1 if sw else md)&1
                if not v(p,'HP',i):i^=1
                if v(p,'HP',i):scheduled=str(i)
                elif sw:scheduled='axe'
        duty[scheduled]+=1
        if scheduled in ('0','1'):
            i=int(scheduled);C['monster_scheduled']+=1;C['missing']+=not len(y);spans[str(span)]+=1
            if span>16 and C['span_witness']<4:
                C['span_witness']+=1;Image.fromarray(pal[a[:240]]).resize((640,480),Image.Resampling.NEAREST).save(D/f'span-{span}-{n}.png')
        if scheduled=='axe':
            C['axe_scheduled']+=1
            if len(x):C['axe_width_gt8']+=int(x.max()-x.min()+1>8)
        for i in (0,1):
            if not v(p,'HP',i) or scheduled=='result':gaps[i]=0;continue
            duty['alive'+str(i)]+=1
            if scheduled==str(i) and len(y):gaps[i]=0;duty['visible'+str(i)]+=1
            else:gaps[i]+=1;mx[i]=max(mx[i],gaps[i])
        adv=not v(p,'Dead') and not v(r,'Dead') and v(r,'Tick')==(v(p,'Tick')+1)%256
        age=60*v(r,'MinBin')+v(r,'SecBin');k=sum(v(r,'HP',i)>0 for i in (0,1))
        if adv:
            occ[k]+=1;mode[(v(r,'RunMode')>>6)&1]+=1;C['max_seconds']=max(C['max_seconds'],age)
            C['growth']+=(v(r,'Growth')-v(p,'Growth'))%256;C['cuts']+=(v(r,'Cuts')-v(p,'Cuts'))%256
            for i in (0,1):
                old,new=v(p,'HP',i),v(r,'HP',i)
                close=v(p,'DoorOpen',i) and not v(r,'DoorOpen',i)
                C['door_closes']+=bool(close)
                if old and not new:
                    C['kills']+=1;pending[i]=[n,v(r,'DoorTimer',i),0]
                elif close and not old and not new and pending[i]:pending[i][2]+=1
                if not old and new:
                    C['spawns']+=1
                    if pending[i]:
                        t,delay,cl=pending[i];respawns.append([i,t,n,delay,cl,n-t-32*(delay+10*cl)])
                    pending[i]=None
        if not v(p,'Dead') and v(r,'Dead'):
            rounds.append(age);deaths.append(dict(frame=n,seconds=age,before=p.hex(),after=r.hex()));pending=[None,None]
            if len(deaths)<=3:Image.fromarray(pal[a[:240]]).resize((640,480),Image.Resampling.NEAREST).save(D/f'death-before-{n}.png')
        C['resets']+=bool(v(p,'Dead') and not v(r,'Dead'))
        w.writerow([n,digest,262,cyc,524,peak,round(rms,3),int(bool(v(r,'RunMode')&64)),int(adv),age,k,scheduled,int(m.sum()),span,*gaps,v(r,'DoorOpen'),v(r,'DoorOpen',1),v(r,'Dead')])
assert C['frames']==N and off==len(pcm)
out=dict(stats=dict(C),occupancy=dict(occ),difficulty=dict(mode),p1_spans=dict(spans),duty=dict(duty),max_gap=mx,completed_round_seconds=rounds,death_witnesses=deaths,respawn_intervals=respawns,pcm_samples=len(pcm),pcm_sha256=hashlib.sha256(pcm.tobytes()).hexdigest())
(D/'independent-av.json').write_text(json.dumps(out,indent=2));print('CL1_NATIVE_SUMMARY '+json.dumps({k:v for k,v in out.items() if k not in ('death_witnesses','respawn_intervals')}))
assert C['clipped']==C['missing']==0 and all(-31<=z[-1]<=0 for z in respawns),(C,respawns)
