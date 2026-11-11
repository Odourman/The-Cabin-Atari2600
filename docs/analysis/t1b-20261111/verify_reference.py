"""Identity/readability check of the immutable pinned T1 package; no game build."""
from pathlib import Path
import zipfile,json,hashlib,sys,importlib.metadata
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
p=ROOT/'reference/T1_COMPLETE_EVIDENCE.zip';b=p.read_bytes();assert len(b)==287763 and hashlib.sha256(b).hexdigest()=='07e50f992421b4aa61d638cf146484dd2c425df6acf33cccd7909c9783b75aef'
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 for info in z.infolist():
  if not info.is_dir():assert (ROOT/'reference/t1'/info.filename).read_bytes()==z.read(info),info.filename
 for row in json.loads(z.read('MANIFEST.json')):assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
 count=len(z.namelist())
rom=ROOT/'reference/t1/inputs/original/build/TheCabin_NTSC_F6.bin';assert hashlib.sha256(rom.read_bytes()).hexdigest()=='23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5'
r={'T1_commit':'9523f98e2daec6708194f5776cb866d84db1ead1','work_order_commit':'debc8b4ebfdc7781d870de8800c23c245279360f','T1_archive_sha256':hashlib.sha256(b).hexdigest(),'T1_archive_entries_verified':count,'all_extracted_reference_bytes_unchanged':True,'existing_ROM_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'no_game_build_performed':True};(OUT/'reference_verification.json').write_text(json.dumps(r,indent=2)+'\n');(OUT/'tool_versions.json').write_text(json.dumps({'python':sys.version,'Pillow':importlib.metadata.version('Pillow'),'py65':importlib.metadata.version('py65')},indent=2)+'\n');print(json.dumps(r,indent=2))
