"""Strict same-size wall table delta, with no changed render instructions."""
from pathlib import Path
import sys,hashlib,json
a,b=map(lambda p:Path(p).read_bytes(),sys.argv[1:3])
stage=sys.argv[3]
assert len(a)==len(b)==16384
assert hashlib.sha256(a).hexdigest()=='9854c78680042542a1b61ced42e56785c3cb909738d3c2752ed8997d0fb0bd64'
want=bytearray(a);offsets=[]
for addr,bits in [(0x3d3,192)]+([(0x413,14)] if stage=='C' else []):
    for d in range(4):
        for row in (5,6):
            i=addr+16*d+row;want[i]|=bits;offsets.append(hex(i))
assert bytes(want)==b
print(json.dumps(dict(stage=stage,sha256=hashlib.sha256(b).hexdigest(),table_offsets=offsets,render_instructions_identical=True,banks1_2_3_identical=True),indent=2))
