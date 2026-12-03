"""Measure long FIRE holds and post-release movement using real native trace. No RAM writes."""
import csv,json,re,sys,collections
from pathlib import Path
D=Path(sys.argv[1]);S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'bank3.sym').read_text(),re.M)}
T={int(n):bytes.fromhex(h) for _,n,sc,h in (l.split(',') for l in (D/'tia.log').read_text().splitlines() if l.startswith('CABIN_FRAME,'))}
def v(r,k):return r[S[k]]
def pos(r):return tuple(v(r,k) for k in ('GirlX','GirlY','XFrac','YFrac'))
C=collections.Counter();dirs=collections.Counter();hold=0;pending=False;release_frame=None;witness=[]
with (D/'sustained-fire-frames.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['frame','fire','swing_before','swing_after','cool','joy','aim','locked','moved','hold_length'])
    for row in csv.DictReader((D/'frame-manifest.csv').open()):
        n=int(row['frame']);p,r=T[n-1],T[n]
        if v(p,'Dead') or v(r,'Dead') or (v(r,'Tick')-v(p,'Tick'))%256!=1:
            hold=0;pending=False;release_frame=None;continue
        fire=not bool(v(r,'Input')&128);locked=fire or v(p,'Swing')>1;moved=pos(p)!=pos(r)
        C['active']+=1;C['locked']+=locked;C['lock_drift']+=locked and moved;C['lock_walk']+=locked and bool(v(r,'Walk'))
        if fire:
            hold+=1;pending=True;release_frame=None;dirs[v(r,'Aim')]+=1
            C['fire_frames']+=1;C['max_hold']=max(C['max_hold'],hold);C['cooldown_gap_locked']+=not v(r,'Swing')
            if v(r,'Swing')==6:C['attack_onsets']+=1
        else:
            if hold>=42:C['completed_long_holds']+=1
            hold=0
            if pending and release_frame is None:release_frame=n
            if pending and not locked and v(r,'JoyIndex') in (7,11,13,14,5,6,9,10):
                C['first_eligible_release']+=1;C['first_eligible_moved']+=moved
                C['max_release_delay']=max(C['max_release_delay'],n-release_frame)
                witness.append(dict(frame=n,release=release_frame,joy=v(r,'JoyIndex'),before=pos(p),after=pos(r),moved=moved))
                pending=False;release_frame=None
        w.writerow([n,int(fire),v(p,'Swing'),v(r,'Swing'),v(r,'Cool'),v(r,'JoyIndex'),v(r,'Aim'),int(locked),int(moved),hold])
out=dict(counts=dict(C),aim_directions=dict(dirs),release_witnesses=witness)
(D/'sustained-fire-summary.json').write_text(json.dumps(out,indent=2));print('SUSTAINED_FIRE '+json.dumps(dict(counts=dict(C),aim_directions=dict(dirs))))
assert C['lock_drift']==C['lock_walk']==0
assert C['max_hold']>=42 and C['cooldown_gap_locked'] and C['first_eligible_moved'],C
