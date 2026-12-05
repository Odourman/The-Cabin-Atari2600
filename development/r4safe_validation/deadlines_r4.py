from pathlib import Path
import collections,gzip,json
D=Path(__file__).parent;out={}
for p in [D/'native'/lane for lane in ('A','B','REACHABLE','DIAG')]+[D/'short'/lane for lane in ('surrogate','late')]:
 j=json.load(open(p/'result.json'));n=j['frames'];delta=json.load(open(p/'tia-time-delta.json'));release={};ws=collections.Counter();gaps=collections.Counter();visible_scan=collections.Counter();last=0;mask=0;prev=None;start=None;nws=0
 for l in gzip.open(p/'candidate/tia.log.gz','rt'):
  s=l.strip().split(',');tag=s[0]
  if tag=='CABIN_FRAME':
   last=int(s[1]);
   if last>=n:break
  elif tag=='VERIFY_TIA_UPDATED':
   a,v,cy,clk=map(int,s[1:]);f=last+1
   if a==1:
    if v&2==0:
     mask=0;release[f]=cy;prev=None;start=cy;nws=0
    else:
     if mask==0 and start is not None and f>3:visible_scan[(cy-start)//76]+=1;ws[nws]+=1
     mask=2;prev=None
   elif mask==0 and a==2 and f>3:
    st=cy*3-clk;nws+=1
    if prev is not None:gaps[st-prev]+=1
    prev=st
 # TIA nonaudio changed timestamps are either redundant blank/WSYNC on same line or earlier blank setup, not visible writes.
 other=[];line_deltas=collections.Counter();same_line_blank=0
 for i,a,b in delta:
  assert a[4]==b[4]==2
  if a[0]==1:
   assert a[1]==b[1]==2 and a[2]*3-a[3]==b[2]*3-b[3];same_line_blank+=1
  elif a[0]==2:
   d=(b[2]*3-b[3])-(a[2]*3-a[3]);assert d in (0,-228);line_deltas[d]+=1
  elif a[0] not in range(0x15,0x1b):
   assert a[2]-b[2]==76 and a[3]==b[3] and i in release and max(a[2],b[2])<release[i];other.append((i,a,b))
 out[p.name]=dict(redundant_blank=same_line_blank,wsync_line_deltas=line_deltas,earlier_setup_writes=len(other),earlier_setup_frames=sorted(set(x[0] for x in other)),setup_min_slack=min((release[i]-a[2] for i,a,b in other),default=None),candidate_setup_min_slack=min((release[i]-b[2] for i,a,b in other),default=None),visible_wsync_per_segment=ws,visible_duration_scanlines=visible_scan,visible_wsync_gaps=gaps)
 print(p.name,out[p.name],flush=True)
(D/'deadline-result.json').write_text(json.dumps(out,indent=2))
