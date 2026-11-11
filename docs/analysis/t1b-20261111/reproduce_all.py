"""Run only five T1B host/CPU-fixture checks; never invokes DASM, Stella or Git."""
from pathlib import Path
import subprocess,sys,json
root=Path(__file__).resolve().parent;out=root/'results';out.mkdir(exist_ok=True);runs=[]
for name,stdout in [('verify_reference.py','reference_summary.json'),('verify_local_certificates.py','local_summary.json'),('check_transitions.py','transition_summary.json'),('probe_chase_extended.py','chase_summary.json'),('render_bypass.py','diagram_stdout.txt')]:
 cmd=[sys.executable,str(root/name)];r=subprocess.run(cmd,cwd=root,capture_output=True);(out/stdout).write_bytes(r.stdout);(out/(Path(name).stem+'.stderr.txt')).write_bytes(r.stderr);runs.append({'command':cmd,'exit_code':r.returncode,'stdout':stdout,'stderr':Path(name).stem+'.stderr.txt'})
 print(name,'exit',r.returncode,flush=True)
 if r.returncode:sys.stderr.buffer.write(r.stderr);raise SystemExit(r.returncode)
(out/'execution.json').write_text(json.dumps(runs,indent=2)+'\n');print('All T1B checks completed. Model proof is in PROOF.md; no game-ROM or runtime conformance claim.')
