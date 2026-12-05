from pathlib import Path
import sys,hashlib,gzip,shutil,json
E=Path('evidence');E.mkdir(exist_ok=True)
lane=sys.argv[1];r=Path('rr1/TheCabin_G6_RR1_NTSC_F6.bin').read_bytes()
assert hashlib.sha256(r).hexdigest()=='55c27a232e360de1e398155a4df8f60d42d7a614ce4be3f6c3dc16935ab3bb3b'
assert r[0x1209:0x1216].hex()=='204bf1208bf1a69fa907958860'
b=bytearray(r);b[0x120a:0x120c]=bytes.fromhex('2af2')
assert hashlib.sha256(b).hexdigest()=='e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8'
(E/'RR1.bin').write_bytes(r);(E/'SAFE.bin').write_bytes(b)
if lane=='diag':
 d=Path('diagnostic/release');tape=d.joinpath('controller-input.bin').read_bytes();shutil.copy('diagnostic/legal-witness.bin',E/'fixture.bin');n=14
elif lane=='reachable':
 d=Path('reference/natural');tape=bytearray(d.joinpath('controller-input.bin').read_bytes()[:36228]);assert tape[36225]==223;tape[36225]=239;n=3665
else:
 d=Path('reference/natural');tape=d.joinpath('controller-input.bin').read_bytes();n=6030
(E/'tape.bin').write_bytes(tape)
print('SAFE_TAPE',lane,n,hashlib.sha256(tape).hexdigest())
