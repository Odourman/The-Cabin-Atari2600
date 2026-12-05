#!/usr/bin/env python3
"""Source-preserving RR1 SAFE builder preparation; no FAST or hole use."""
from pathlib import Path
import tarfile,hashlib,sys
sha=lambda b:hashlib.sha256(b).hexdigest()
archive=Path(sys.argv[1]);out=Path(sys.argv[2]);assert sha(archive.read_bytes())=='7287136f0f30b280e8a85c43e47c89af0fb2c1b84d746e5004a305900890bae2'
out.mkdir(parents=True,exist_ok=True)
with tarfile.open(archive) as t:t.extractall(out,filter='data')
p=out/'fullgame/logic.inc';s=p.read_text();old='GrowBlocked\n        jsr ChooseAlternate\n        jsr SyncTip';assert s.count(old)==1
p.write_text(s.replace(old,'GrowBlocked\n        ; RR1 SAFE: generated catalogue forbids full-path extension.\n        ; Consume the exact same RNG draw; retain SyncTip.\n        jsr Random\n        jsr SyncTip'))
p=out/'fullgame/generate.py';s=p.read_text();old='paths=lib[0]+lib[1]\n';assert s.count(old)==1
p.write_text(s.replace(old,old+'''# RR1 SAFE precondition: reject any same-owner distinct path whose
# complete sequence is a prefix of another (including equal paths).
# Deliberately not an assert: cannot be disabled with python -O.
if len(paths)!=16 or any(paths[i]==paths[j][:len(paths[i])]
    for i in range(16) for j in range((i//8)*8,(i//8)*8+8) if i!=j):
    raise RuntimeError("RR1 SAFE: full path can extend or duplicate within owner group")
'''))
