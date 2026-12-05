import sys,gzip,hashlib,re,json,shutil
from pathlib import Path
E=Path('evidence');E.mkdir(exist_ok=True)
lane=sys.argv[1]
src=Path('frozen/TheCabin_G6_NTSC_F6.bin');raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796'
new=bytearray(raw);new[0x143c:0x153c]=bytes(256);new[0x2023:0x2ba3]=bytes(2944)
assert hashlib.sha256(new).hexdigest()=='55c27a232e360de1e398155a4df8f60d42d7a614ce4be3f6c3dc16935ab3bb3b'
(E/'G6.bin').write_bytes(raw);(E/'G6-RR1.bin').write_bytes(new)
if lane=='diag':
 d=Path('diagnostic/release');tape=d.joinpath('controller-input.bin').read_bytes();shutil.copy('diagnostic/legal-witness.bin',E/'fixture.bin');n=14
elif lane=='reachable':
 d=Path('reference/natural');tape=d.joinpath('controller-input.bin').read_bytes();p=bytearray(tape[:36228]);assert p[36225]==223;p[36225]=239;tape=p;n=3665
else:
 d=Path('reference/natural');tape=d.joinpath('controller-input.bin').read_bytes();n=6030
(E/'tape.bin').write_bytes(tape)
if lane!='reachable':
 o=E/'historical';o.mkdir()
 for f in ('native-frames.gz','p1-mask.gz','native-audio.s16'):shutil.copy(d/f,o/f)
 (o/'tia.log').write_bytes(gzip.decompress((d/'tia.log.gz').read_bytes()))
print('RR_INPUT',lane,n,hashlib.sha256(tape).hexdigest())
