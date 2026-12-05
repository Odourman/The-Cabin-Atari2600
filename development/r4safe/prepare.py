from pathlib import Path
import hashlib,sys,shutil
E=Path('evidence');E.mkdir(exist_ok=True)
lane=sys.argv[1];r=Path('safe/TheCabin_G6_RR1_SAFE_NTSC_F6.bin').read_bytes()
assert hashlib.sha256(r).hexdigest()=='e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8'
# Reconstruct the exact already-native-DASM-built delta from separately sealed bytes.
patch=bytes.fromhex(Path('development/r4safe/r4-body.hex').read_text())
assert len(patch)==158
b=bytearray(r);b[0x1027:0x10d8]=patch+bytes([0xea])*(0x10d8-0x1027-len(patch))
assert hashlib.sha256(b).hexdigest()=='3b1e73ce2704b161fb31c471b32afac94b8368fcdf5452a852dbcb320b31a033'
(E/'SAFE.bin').write_bytes(r);(E/'R4.bin').write_bytes(b)
if lane=='diag':
 d=Path('diagnostic/release');tape=d.joinpath('controller-input.bin').read_bytes();shutil.copy('diagnostic/legal-witness.bin',E/'fixture.bin');n=14
elif lane=='reachable':
 d=Path('reference/natural');tape=bytearray(d.joinpath('controller-input.bin').read_bytes()[:36228]);assert tape[36225]==223;tape[36225]=239;n=3665
else:
 d=Path('reference/natural');tape=d.joinpath('controller-input.bin').read_bytes();n=6030
(E/'tape.bin').write_bytes(tape)
print('R4_TAPE',lane,n,hashlib.sha256(tape).hexdigest())
