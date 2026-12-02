"""Postprocess original AV artifacts without rerunning the production ROM.
RunMode bit 6: 0=B Normal, 1=A Expert. Original workflow reversed these.
Preserve original stats, count startup contamination explicitly.
"""
import json,sys
from pathlib import Path
p=Path(sys.argv[1]); want={'A':'1','B':'0'}[sys.argv[2]]
a=json.loads(p.read_text()); n=sum(a['difficulty'].values()); bad=sum(v for k,v in a['difficulty'].items() if k!=want)
assert n and bad/n < .05,(n,bad)
print(json.dumps(dict(expected_bit=want,active=n,wrong_mode_active=bad,coverage=n-bad,source=str(p)),indent=2))
