#!/usr/bin/env python3
from pathlib import Path
import collections,gzip,json
D=Path(__file__).parent
out={}
for p in sorted((D/'native').iterdir()):
 if not (p/'result.json').exists():continue
 j=json.load(open(p/'result.json'));n=j['frames'];delta=json.load(open(p/'tia-time-delta.json'))
 ends={};last=0;mask=0;previous=None;gaps=collections.Counter();ws=collections.Counter();visible_scan=collections.Counter();nws=0;laststart=None;first_release=None
 for l in gzip.open(p/'candidate/tia.log.gz','rt'):
  s=l.strip().split(',');tag=s[0]
  if tag=='CABIN_FRAME':
   last=int(s[1]);
   if last>=n:break
  elif tag=='VERIFY_TIA_UPDATED':
   a,v,cy,clk=map(int,s[1:]);f=last+1
   if a==1:
    if v&2==0:
     mask=0;ends[f]=cy;previous=None;first_release=cy;nws=0;laststart=None
    else:
     if mask==0 and first_release is not None and f>3:visible_scan[(cy-first_release)//76]+=1;ws[nws]+=1
     mask=2;previous=None
   elif mask==0 and a==2 and f>3:
    st=cy*3-clk;nws+=1
    if previous is not None:gaps[st-previous]+=1
    previous=st
 # All non-WSYNC changed VBLANK writes occur earlier by whole lines with identical horizontal clocks.
 normal=[(a,b) for a,b in delta if a[1]!=2];assert all(a[3]>b[3] and (a[3]-b[3])%76==0 and a[4]==b[4] and a[5]==b[5]==2 for a,b in normal)
 assert all(a[0] in ends and a[3]<ends[a[0]] and b[3]<ends[b[0]] for a,b in delta)
 # Actual visible-release and prior TIA values/time sequence already exact under differential.
 r={'changed':len(delta),'changed_non_wsync':len(normal),'non_wsync_shift_cycles':dict(collections.Counter(a[3]-b[3] for a,b in normal)),'latest_changed_write_before_release_cycles':min((ends[b[0]]-b[3] for a,b in delta),default=None),'baseline_min_changed_write_before_release_cycles':min((ends[a[0]]-a[3] for a,b in delta),default=None),'late_wsync_count':sum(b[3]>a[3] for a,b in delta),'visible_wsync_start_gap_color_clocks':dict(gaps),'visible_wsync_per_segment':dict(ws),'visible_phase_duration_floor_scanlines':dict(visible_scan)}
 out[p.name]=r;print(p.name,r,flush=True)
(D/'deadline-result.json').write_text(json.dumps(out,indent=2))
