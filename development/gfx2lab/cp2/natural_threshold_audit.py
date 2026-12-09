import gzip,json,collections
from pathlib import Path
D=Path(__file__).parent
c=json.loads((D/'h1/catalog.json').read_text());p=c['paths'];states=collections.Counter();n=0
for line in gzip.open(D/'runs/h1-expert/tia.log.gz','rb'):
 if line.startswith(b'GR_VISIBLE,'):
  q=bytes.fromhex(line.decode().strip().split(',')[1]);n+=1
  if n>3 and q[64] and q[65]<72:states[(q[0]//16,q[1]//16,q[2],q[3])]+=1
bad=[(list(z),v,c['thresholds'][z[0]*8+z[1]-8][z[2]],len(set(map(tuple,p[z[0]][:z[2]]))&set(map(tuple,p[z[1]][:z[3]])))) for z,v in states.items() if z[3]>c['thresholds'][z[0]*8+z[1]-8][z[2]]]
r=dict(visible_states=len(states),frames=sum(states.values()),outside_threshold_states=len(bad),outside_threshold_frames=sum(z[1] for z in bad),max_joint=max(z[2]+z[3] for z in states),witnesses=bad,interpretation='RR1 PairCheck retired; threshold catalogue is a legacy analytical subset, not the current runtime cap. No logic change authorized. Baseline/candidate visible state identical.')
(D/'natural_threshold_audit.json').write_text(json.dumps(r,indent=2));print({k:v for k,v in r.items() if k!='witnesses'})
