"""First RIOT polls, all poststartup frames; preserve worst RAM and exact input."""
import json,sys,collections,csv
from pathlib import Path
D=Path(sys.argv[1]);c=collections.Counter();p=[];prev=None;worst={};bad=[]
with (D/'timer-audit.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['frame','lines','vb','os','vb_flags','os_flags'])
 for l in (D/'tia.log').read_text().splitlines():
  if l.startswith('HEALTH_TIMINT,'):p.append(tuple(map(int,l.split(',')[1:])))
  elif l.startswith('CABIN_FRAME,'):
   _,n,sc,h=l.split(',');n=int(n);sc=int(sc)
   if n<=3:
    c['startup']+=1;c['startup_non262']+=sc!=262
   else:
    c['frames']+=1;c['raster_bad']+=sc!=262
    if len(p)!=2:c['poll_pair_bad']+=1;bad.append([n,'pair',p,prev,h])
    else:
     vb,os=p;w.writerow([n,sc,vb[1],os[1],vb[3],os[3]])
     c['bit7']+=bool((vb[3]|os[3])&128);c['pa7']+=bool((vb[3]|os[3])&64)
     c['over_vb']+=vb[1]>2600;c['over_os']+=os[1]>2150;c['over_stretch']+=os[1]>2050
     for k,z in [('vb',vb),('os',os)]:
      if z[1]>c['max_'+k]:c['max_'+k]=z[1];worst[k]=dict(frame=n,polls=p,before=prev,after=h)
     if sc!=262 or (vb[3]|os[3])&128 or vb[1]>2600 or os[1]>2150:bad.append([n,'budget',p,prev,h])
   prev=h;p=[]
out=dict(counts=dict(c),worst=worst,failures=bad);(D/'timer-audit.json').write_text(json.dumps(out,indent=2));print('CL1_TIMING '+json.dumps(dict(c)),flush=True)
assert c['frames'] and not any(c[k] for k in ('raster_bad','poll_pair_bad','bit7','over_vb','over_os')),out
