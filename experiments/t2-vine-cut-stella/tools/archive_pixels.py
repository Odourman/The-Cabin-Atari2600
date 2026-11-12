#!/usr/bin/env python3
"""Lossless raw evidence packaging, retaining every input pixel buffer."""
from pathlib import Path
import zipfile,json,hashlib
R=Path(__file__).resolve().parents[1]
for folder in sorted((R/'evidence').glob('**/pixels')):
 if not folder.is_dir():continue
 files=[p for p in sorted(folder.iterdir()) if p.is_file()];manifest=[];out=folder.with_suffix('.zip')
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,9) as z:
  for p in files:
   b=p.read_bytes();info=zipfile.ZipInfo(p.name,(2026,11,12,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
   manifest.append({'path':p.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
  info=zipfile.ZipInfo('MANIFEST.json',(2026,11,12,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,json.dumps(manifest,indent=2)+'\n')
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None
  for row in manifest:
   b=z.read(row['path']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 print(out.relative_to(R),len(files),out.stat().st_size)
