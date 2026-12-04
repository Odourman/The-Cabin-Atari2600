"""Actual TIA write trace paired to native frames; CPU event-fixture comparison is separate."""
import sys,re,json,csv,collections
from pathlib import Path
D=Path(sys.argv[1])
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
events=collections.Counter();counts=collections.Counter();pending=[];R={};A={}
for l in (D/'tia.log').read_text().splitlines():
    if l.startswith('CABIN_AUDIO,'):
        _,reg,val,cyc=l.split(',');pending.append((reg,int(val),int(cyc)))
    elif l.startswith('CABIN_FRAME,'):
        _,n,sc,h=l.split(',');n=int(n);R[n]=bytes.fromhex(h);A[n]=pending;pending=[]
manifest=list(csv.DictReader((D/'frame-manifest.csv').open()))
def v(r,k):return r[S[k]]
pairs={('AUDC0',8,'AUDF0',2):'hit',('AUDC1',3,'AUDF1',28):'spawn',('AUDC1',2,'AUDF1',6):'door',('AUDC1',12,'AUDF1',4):'death'}
with (D/'audio-register-frames.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['frame','writes','hit','spawn','door','death','volume0','volume1','expected0','expected1'])
    for row in manifest:
        n=int(row['frame']);p=R[n-1];r=R[n];writes=A[n];seen=collections.Counter();vol={}
        for i,(reg,val,cyc) in enumerate(writes):
            if reg.startswith('AUDV'):
                assert val in (0,6),(n,reg,val)
                vol[reg]=val
            elif reg.startswith('AUDC'):
                assert i+1<len(writes),(n,reg)
                nxt=(*writes[i+1][:2],);key=(reg,val,*nxt)
                assert key in pairs,(n,key)
                seen[pairs[key]]+=1
            elif reg=='AUDF1' and (not i or writes[i-1][0]!='AUDC1'):
                assert v(p,'Dead') and v(p,'SndB') and val==(v(p,'Dead')>>1)+4,(n,val)
                counts['death_pitch_writes']+=1
            elif reg=='AUDF0':
                assert i and writes[i-1][0]=='AUDC0',(n,reg)
        # Game phase writes both channel volumes once; InitGame may zero them again.
        advancing=not v(p,'Dead') and not v(r,'Dead') and v(r,'Tick')==(v(p,'Tick')+1)%256
        exp0=6 if v(p,'SndA') else 0;exp1=6 if v(p,'SndB') else 0
        if advancing:
            assert vol.get('AUDV0')==exp0 and vol.get('AUDV1')==exp1,(n,vol,exp0,exp1)
            want_hit=bool(v(r,'MonsterHits')!=v(p,'MonsterHits') or v(r,'SkipGrow'))
            assert bool(seen['hit'])==want_hit,(n,want_hit,seen)
            counts['matched_live_volume_frames']+=1
            counts['silent_live_frames']+=exp0==exp1==0
        events.update(seen);counts['frames']+=1
        w.writerow([n,json.dumps(writes),*[seen[k] for k in ('hit','spawn','door','death')],vol.get('AUDV0',''),vol.get('AUDV1',''),exp0,exp1])
assert counts['frames']==int(__import__('os').environ.get('CABIN_FRAME_COUNT','18000'))
out={'counts':dict(counts),'events':dict(events),'allowed_sfx_pairs':[list(k) for k in pairs],'note':'Native register writes, not generated audio. Hit gate uses actual damage telemetry. Matched CPU fixtures compare complete envelope sequences to frozen baseline.'}
(D/'audio-register-summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
