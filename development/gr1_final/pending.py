"""Use actual assembled CPU OS phase to derive pending states, then native
captures inject both the original and pending state. No synthetic gameplay video."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
src=(R/'development/r5/z7_phase.py').read_text().split('for mode in (0,64,128,192):')[0]
ns={'__file__':str(R/'development/r5/z7_phase.py')}
exec(src,ns)
M=ns['Mem'];frame=ns['frame']
class Bus(M):
 def __getitem__(self,a):
  if a==12:return 0
  return super().__getitem__(a)
 def __setitem__(self,a,v):
  if a==12:return
  return super().__setitem__(a,v)
raw=Path(sys.argv[1]).read_bytes();assert len(raw)%117==0
out=bytearray()
for i in range(0,len(raw),117):
 r=bytearray(raw[i:i+117]);r[0x38]=0;m=Bus();m.m[128:245]=r;m.m[0x280]=255;m.m[0x282]=255
 out.extend(r);frame(m);out.extend(m.m[128:245])
Path(sys.argv[2]).write_bytes(out)
