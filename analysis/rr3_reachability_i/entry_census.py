"""Count both surviving and fatal dual-monster entry frames; no input changes."""
import json,gzip,collections
from pathlib import Path
D=Path(__file__).resolve().parent;V=D.parent/'ver'; ps=[(V/x['lane'],True) for x in json.load(open(D/'trajectory.json')) if x['natural']]+[(p.parent,False) for p in (D/'natural').glob('*/run.json')];out=[]
for p,arch in ps:
 c=collections.Counter();prev=None
 for l in gzip.open(p/'tia.log.gz','rb'):
  if not l.startswith(b'CABIN_FRAME,'):continue
  _,i,lines,h=l.strip().split(b',');i=int(i);a=bytes.fromhex(h.decode());b=prev;prev=a
  if i<4 or b is None or not b[64] or b[65]:continue
  if b[69] and b[70]:
   c['dual_entry']+=1;c['dual_fatal']+=bool(a[65]);c['dual_fresh_input']+=bool(not b[19] and not b[110]&128);c['dual_cut']+=(a[24]-b[24])%256==1
 print(str(p),dict(c));out.append(dict(lane=str(p),archived=arch,counts=c))
(D/'entry_census.json').write_text(json.dumps(out,indent=2))
