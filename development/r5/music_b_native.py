"""Native trace/PCM audit and short unmodified TIA excerpts; no synthesised audio."""
import json,re,csv,math,wave
from pathlib import Path
import numpy as np
D=Path('stella-evidence')
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path('fullgame/build/bank3.sym').read_text(),re.M)}
T={int(n):(int(sc),bytes.fromhex(h)) for _,n,sc,h in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
M=list(csv.DictReader((D/'frame-manifest.csv').open()))
pcm=np.fromfile(D/'audio-trim.s16',dtype='<i2')
def v(r,k):return r[S[k]]
counts={};samples={};start=0;rows=[]
for row in M:
    n=int(row['frame']);sc,r=T[n];assert sc==262
    count=int(row['samples_this_frame']);end=start+count;mins,sec,fc=[v(r,k) for k in ('MinBin','SecBin','FrameCnt')]
    tier=0 if mins==0 and sec<30 else 1 if mins==0 else 2 if mins<2 else 3 if mins<4 else 4 if mins<8 else 5
    p=[72,60,48,40,33,28][tier]
    eligible=not any(v(r,k) for k in ('Dead','Swing','SndA','SndB')) and v(r,'InitFlag')
    pulse=eligible and (sec*60+fc)%p<9
    counts[str(tier)]=counts.get(str(tier),0)+1
    rows.append((n,tier,mins,sec,fc,int(eligible),int(pulse),start,end))
    if pulse:
        note=['D3','F3','A3','D3'][sec&3]
        samples.setdefault(note,[]).append((start,end))
    start=end
assert start==len(pcm)
with (D/'audio-frame-audit.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['frame','tier','min','sec','framecnt','sfx_free','expected_pulse','sample_start','sample_end']);w.writerows(rows)
def wav(name,x):
    with wave.open(str(D/name),'wb') as w:w.setparams((1,2,31400,0,'NONE','not compressed'));w.writeframes(x.astype('<i2').tobytes())
wav('B-native-low.wav',pcm[:31400*20])
for tier in sorted(set(r[1] for r in rows)):
    a=next(r[7] for r in rows if r[1]==tier);wav(f'B-native-tier{tier}.wav',pcm[a:a+31400*12])
# Estimate fundamental from contiguous eligible runs, ignoring one-frame edges.
notes={}
for note,spans in samples.items():
    runs=[]
    for a,b in spans:
        if runs and runs[-1][1]==a:runs[-1]=(runs[-1][0],b)
        else:runs.append((a,b))
    runs.sort(key=lambda t:t[1]-t[0],reverse=True)
    for a,b in runs:
        if b-a<3000:continue
        x=pcm[a+524:b-524].astype(float);x-=x.mean()
        spec=np.abs(np.fft.rfft(x*np.hanning(len(x)),n=65536))
        lo=round(90*65536/31400);hi=round(260*65536/31400)
        i=lo+int(np.argmax(spec[lo:hi]));freq=i*31400/65536
        target={'D3':146.832,'F3':174.614,'A3':220.0}[note]
        notes[note]={'peak_hz':freq,'cents':1200*math.log2(freq/target),'sample_count':len(x),'source_sample_start':a};break
(D/'audio-native-audit.json').write_text(json.dumps({'frames':len(M),'tiers':counts,'fundamental_estimates':notes,'limitations':'RAM-correlated eligible windows, native mixed PCM; natural agent may not reach every tier. CPU test covers all tiers.'},indent=2))
print((D/'audio-native-audit.json').read_text())
assert len(M)==18000 and len(notes)>0
