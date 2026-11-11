"""Run only the delivered T1 host checks; never invoke assembler or Stella."""
from pathlib import Path
import subprocess,sys,json,hashlib
root=Path(__file__).resolve().parent
for name in ('verify_inputs.py','analyze_geometry.py','coverage_and_artwork.py','probe_existing_chase.py','probe_root_regrowth.py'):
 r=subprocess.run([sys.executable,str(root/name)],cwd=root,capture_output=True)
 if r.returncode:
  sys.stderr.buffer.write(r.stderr);raise SystemExit(r.returncode)
 print(name,'exit',r.returncode)
print('All T1 host checks completed; no game ROM build or native timing claim.')
