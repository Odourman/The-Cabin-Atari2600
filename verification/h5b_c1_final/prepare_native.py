"""Frozen inputs only. Build independent copies; never patch cartridge bytes."""
from pathlib import Path
import zipfile,tarfile,hashlib,subprocess,os,json,zlib,base64
root=Path.cwd();e=root/'evidence';e.mkdir(exist_ok=True)
with zipfile.ZipFile(root/'development/h5b_c1/THE_CABIN_H5B_C1_EVIDENCE.zip') as z:
 for name in ('THE_CABIN_CAL8B_HEALTH_H5B_source.tar.gz','THE_CABIN_H5B_C1_source.tar.gz'):
  (e/name).write_bytes(z.read(name))
expected=['2f580c04dc607fd5d2760a34bf135ef178fd9d54563bf90c2ce6ceb86b95dd0f','fd09e1de7392fdd85a28d97d989ed5b9299b436a5704935ea3435d491b6b3b32']
for arm,name,digest in zip(('h5b','c1'),('THE_CABIN_CAL8B_HEALTH_H5B_source.tar.gz','THE_CABIN_H5B_C1_source.tar.gz'),expected):
 d=e/('source-'+arm);d.mkdir(exist_ok=True)
 with tarfile.open(e/name) as t:t.extractall(d,filter='data')
 with (e/('build-'+arm+'.log')).open('w') as f:subprocess.run(['sh',str(d/'fullgame/build.sh')],check=True,stdout=f,stderr=subprocess.STDOUT)
 b=(d/'fullgame/build/TheCabin_NTSC_F6.bin').read_bytes();assert len(b)==16384 and hashlib.sha256(b).hexdigest()==digest
 (e/(arm+'.bin')).write_bytes(b)
tapes=json.loads((root/'verification/h5b_c1_final/rescue_tapes.json').read_text())
for mode,s in tapes.items():(e/(mode+'.tape')).write_bytes(zlib.decompress(base64.b64decode(s)))
print('INDEPENDENT_NATIVE_INPUT_BUILD_IDENTITIES_PASS',expected)
