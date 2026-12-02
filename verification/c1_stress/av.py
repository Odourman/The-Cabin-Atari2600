"""Every selected raw frame + every PCM sample; independent integrity, gameplay and audio oracle."""
import sys,csv,gzip,struct,hashlib,json,re,collections,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(sys.argv[1]); S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
B={m[1]:int(m[2],16)-0xf000 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank0.sym').read_text(),re.M)}
def v(r,k,i=0):return r[S[k]+i]
R={};A={};pending=[]
for l in (D/'tia.log').read_text().splitlines():
    if l.startswith('CABIN_AUDIO,'):
        _,reg,val,cyc=l.split(',');pending.append((reg,int(val),int(cyc)))
    elif l.startswith('CABIN_FRAME,'):
        _,n,sc,h=l.split(',');n=int(n);R[n]=(int(sc),bytes.fromhex(h));A[n]=pending;pending=[]
manifest={int(r['frame']):r for r in csv.DictReader((D/'frame-manifest.csv').open())}
assert len(manifest)==18000 and list(manifest)==list(range(11,18011))
rom=(D/'TheCabin_NTSC_F6.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()=='9ec5e3a23ac9e808d0ec8b7e0a79700664b8cbc277f4464ad52c8e610b5dbfd5'
pcm=np.fromfile(D/'audio-trim.s16',dtype='<i2');assert len(pcm)==18000*524
stats=collections.Counter();occ=collections.Counter();doors=collections.Counter();diff=collections.Counter();gaps=[0,0];maxg=[0,0];events=collections.Counter();spawns=[];deaths=[];rounds=[];prev=None;prevcyc=None;prevsample=None;sampleoff=0;last=0
pal=np.array(json.loads((D/'palette.json').read_text()),dtype=np.uint8)
def bitmap(i,flip=False):
    a=rom[B['Sprite'+str(i)]:B['Sprite'+str(i)]+12]
    bm=np.array([[bool(z&(1<<(7-k))) for k in range(8)] for z in a])
    return bm[:,::-1] if flip else bm
def saved(n,a,name):
    Image.fromarray(pal[a[:240]]).resize((640,480),Image.Resampling.NEAREST).save(D/(name+f'-{n}.png'))
with gzip.open(D/'native-frames.gz','rb') as f,(D/'independent-frame-audit.csv').open('w',newline='') as out:
    sz=struct.unpack('<I',f.read(4))[0];assert sz==51200
    w=csv.writer(out);w.writerow(['frame','hash','scanlines','sample_count','peak','rms','alive','minute','second','occupancy','door0','door1','p0_exact','p1_expected','p1_span','p1_exact','fire_locked','lock_drift','death'])
    while True:
        hdr=f.read(24)
        if not hdr:break
        assert len(hdr)==24
        n,cyc,sample=struct.unpack('<QQQ',hdr);raw=f.read(sz);assert len(raw)==sz and n==last+1;last=n
        if n not in manifest:
            prevcyc=cyc;prevsample=sample;continue
        row=manifest[n];h=hashlib.sha256(raw).hexdigest()
        assert h==row['pixel_sha256'] and cyc==int(row['cpu_cycles']) and sample==int(row['audio_samples'])
        assert cyc>prevcyc and sample-prevsample==524 and R[n][0]==262
        prevcyc=cyc;prevsample=sample
        p=R[n-1][1];r=R[n][1];a=np.frombuffer(raw,np.uint8).reshape(320,160);field=a[78:178]
        samples=pcm[sampleoff:sampleoff+524].astype(np.int32);sampleoff+=524
        stats['clipped_samples']+=int(np.sum((samples==32767)|(samples==-32768)))
        stats['silent_pcm_frames']+=not np.any(samples);peak=int(np.max(np.abs(samples)));rms=float(np.sqrt(np.mean(samples.astype(float)**2)))
        stats['max_peak']=max(stats['max_peak'],peak);stats['frames']+=1
        stats['identical_raw_frames']+=h==prev;prev=h
        advancing=not v(p,'Dead') and not v(r,'Dead') and v(r,'Tick')==(v(p,'Tick')+1)%256
        locked=advancing and (not(v(r,'Input')&128) or v(p,'Swing')>1)
        drift=locked and (any(v(p,k)!=v(r,k) for k in ('GirlX','GirlY','XFrac','YFrac')) or v(r,'Walk'))
        stats['locked']+=locked;stats['lock_drift']+=bool(drift);stats['cooldown_locked']+=bool(locked and not v(r,'Swing'))
        stats['release_moves']+=bool(advancing and not locked and v(p,'PrevFire') and any(v(p,k)!=v(r,k) for k in ('GirlX','GirlY','XFrac','YFrac')))
        p0='';scheduled='';span=0;exact=''
        alive=not v(p,'Dead') and not v(r,'Dead')
        if alive:
            x,y=v(p,'GirlX')+31,v(p,'GirlY');pose=1+((v(p,'Tick')>>3)&1) if v(p,'Walk') else 0
            expected=np.zeros_like(field,dtype=bool);expected[y:y+12,x:x+8]=bitmap(pose,bool(v(p,'Facing')&8))
            p0=int(np.array_equal(field==30,expected));stats['p0_checked']+=1;stats['p0_bad']+=not p0
            if not p0 and stats['p0_bad']<=3:saved(n,a,'p0')
        if v(p,'Dead')<72:
            d=tuple(v(p,'DoorOpen',i) for i in (0,1));doors[str(d)]+=1
            L=field[np.ix_(list(range(41,48))+list(range(49,56)),list(range(8,24)))]
            Q=field[np.ix_(list(range(41,48))+list(range(49,56)),list(range(136,148)))]
            stats['panel_bad']+=int((L!=36).sum()+(Q!=36).sum())
            stats['green_wall']+=int((field[:,132:]==198).sum())
            md=(v(p,'MonDir')+1)&255;sw=v(p,'Swing')
            if sw and md&1:scheduled='axe'
            else:
                i=(md>>1 if sw else md)&1
                if not v(p,'HP',i):i^=1
                if v(p,'HP',i):
                    scheduled=str(i);x,y=v(p,'MonsterX',i)+31,v(p,'MonsterY',i)
                    mask=field[max(0,y-2):min(100,y+16),max(28,x):min(132,x+8)]==0
                    yy,xx=np.where(mask);span=int(yy.max()-yy.min()+1) if len(yy) else 0
                    bm=bitmap(5+((v(p,'Tick')>>3)&1),v(p,'ChaseDir',i)==1)
                    exact=int(any(np.array_equal(field[q:q+12,x:x+8]==0,bm) for q in range(max(0,y-1),min(88,y+1)+1)))
                    stats['p1_scheduled']+=1;stats['p1_missing_correlated']+=span==0;stats['p1_span14']+=span==14;stats['p1_nonexact']+=not exact
                    if (span==14 or (not exact and y in (38,39))) and stats['p1_nonexact']<=8:saved(n,a,'p1')
                elif sw:scheduled='axe'
            for i in (0,1):
                if not v(p,'HP',i):gaps[i]=0;continue
                if scheduled==str(i) and span:gaps[i]=0
                else:gaps[i]+=1;maxg[i]=max(maxg[i],gaps[i])
        if advancing:
            count=sum(v(r,'HP',i)>0 for i in (0,1));occ[count]+=1;diff[(v(r,'RunMode')>>6)&1]+=1
            stats['max_seconds']=max(stats['max_seconds'],60*v(r,'MinBin')+v(r,'SecBin'))
            for i in (0,1):
                if not v(p,'HP',i) and v(r,'HP',i):spawns.append([n,i,v(r,'MinBin'),v(r,'HP',i),v(r,'Speed',i)])
                stats['door_closes']+=bool(v(p,'DoorOpen',i) and not v(r,'DoorOpen',i))
                stats['kills']+=bool(v(p,'HP',i) and not v(r,'HP',i))
            stats['growth']+=(v(r,'Growth')-v(p,'Growth'))%256
            stats['cuts']+=(v(r,'Cuts')-v(p,'Cuts'))%256
        death=not v(p,'Dead') and bool(v(r,'Dead'))
        if death:
            age=60*v(r,'MinBin')+v(r,'SecBin');rounds.append(age);deaths.append(dict(frame=n,seconds=age,before=p.hex(),after=r.hex()))
            if len(deaths)<=8:saved(n,a,'death-before')
        stats['resets']+=bool(v(p,'Dead') and not v(r,'Dead'))
        writes=A[n];seen=collections.Counter();vol={}
        allowed={('AUDC0',8,'AUDF0',2):'hit',('AUDC1',3,'AUDF1',28):'spawn',('AUDC1',2,'AUDF1',6):'door',('AUDC1',12,'AUDF1',4):'death'}
        for i,(reg,val,cycle) in enumerate(writes):
            if reg.startswith('AUDV'):
                stats['bad_volume']+=val not in (0,6);vol[reg]=val
            elif reg.startswith('AUDC'):
                k=(reg,val,*writes[i+1][:2]) if i+1<len(writes) else (reg,val)
                if k in allowed:seen[allowed[k]]+=1
                else:stats['unexpected_sound']+=1
        events.update(seen)
        if advancing:
            stats['audio_volume_mismatch']+=vol.get('AUDV0')!=(6 if v(p,'SndA') else 0) or vol.get('AUDV1')!=(6 if v(p,'SndB') else 0)
            stats['audio_hit_mismatch']+=bool(seen['hit'])!=bool(v(r,'MonsterHits')!=v(p,'MonsterHits') or v(r,'SkipGrow'))
        w.writerow([n,h,262,len(samples),peak,round(rms,3),int(alive),v(r,'MinBin'),v(r,'SecBin'),sum(v(r,'HP',i)>0 for i in (0,1)),v(r,'DoorOpen'),v(r,'DoorOpen',1),p0,scheduled,span,exact,int(locked),int(bool(drift)),int(death)])
assert stats['frames']==18000 and sampleoff==len(pcm)
result=dict(stats=dict(stats),occupancy=dict(occ),difficulty=dict(diff),door_states=dict(doors),max_correlated_p1_gap=maxg,events=dict(events),spawn_events=spawns,death_witnesses=deaths,completed_round_seconds=rounds,pcm_samples=len(pcm),pcm_min=int(pcm.min()),pcm_max=int(pcm.max()),pcm_sha256=hashlib.sha256(pcm.tobytes()).hexdigest(),limitations='P1 correlated black region, not hardware object-ID proof; death captures render previous state, exact Contact instant requires CPU fixture; algorithmic audit not human review.')
(D/'independent-av.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k not in ('death_witnesses','spawn_events')},indent=2))
assert not any(stats[k] for k in ('clipped_samples','lock_drift','p0_bad','panel_bad','green_wall','bad_volume','unexpected_sound','audio_volume_mismatch','audio_hit_mismatch')),stats
