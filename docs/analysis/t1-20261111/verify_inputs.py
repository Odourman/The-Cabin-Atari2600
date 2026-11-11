"""Verify immutable packaged inputs and evaluate generators with all writes intercepted."""
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import json,hashlib,re,sys,runpy
ROOT=Path(__file__).resolve().parent;manifest=json.loads((ROOT/'input_manifest.json').read_text())
for row in manifest['files']:
 b=(ROOT/row['path']).read_bytes();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],row['path']
original=ROOT/'inputs/original';src=original/'src';captured={};old=sys.dont_write_bytecode;sys.dont_write_bytecode=True;sys.path.insert(0,str(src))
def capture(path,data,*args,**kwargs):captured[str(path)]=data.encode();return len(data)
with patch.object(Path,'write_text',capture):runpy.run_path(str(src/'generate.py'),run_name='__main__')
sys.path.pop(0);sys.dont_write_bytecode=old
for p,data in captured.items():
 if '/src/' in p:assert Path(p).read_bytes()==data,p
sym=lambda n:{m[1]:m[2] for m in re.finditer(r'^(\w+)\s+([0-9a-f]+)',(original/f'build/{n}.sym').read_text(),re.M)}
b1,b3=sym('bank1'),sym('bank3');labels={'GirlPages':b1['GirlPages'],'MidKernel':b1['MidKernel'],'MonsterPair':b1['MonsterPair'],'AxePair1':b3['AxePair1'],'AxePair2':b3['AxePair2']};assert (src/'renderlabels.inc').read_text()==''.join(f'{n} = ${a}\n' for n,a in labels.items())
rom=(original/'build/TheCabin_NTSC_F6.bin').read_bytes();assert len(rom)==16384 and hashlib.sha256(rom).hexdigest()=='23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5';assert rom==b''.join((original/f'build/bank{i}.bin').read_bytes() for i in range(4))
a=Image.open(ROOT/'inputs/frozen-step3a/D00_CC_160x192.png').convert('RGB');b=Image.open(original/'assets/doors/D00_CC.png').convert('RGB');assert a.size==b.size and a.tobytes()==b.tobytes()
r={'input_files_verified':len(manifest['files']),'all_manifest_hashes_match':True,'generator_outputs_match_preserved_sources_without_disk_writes':True,'renderlabels_match_preserved_bank_symbols':True,'existing_rom_sha256':hashlib.sha256(rom).hexdigest(),'closed_cabin_pixels_match_frozen_step3a':True,'no_game_build_performed':True}
(ROOT/'results/input_verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
