"""Verify native build is byte-for-byte unchanged except C4 graphics/timing."""
from pathlib import Path
import hashlib,sys,json
a,b=map(lambda p:Path(p).read_bytes(),sys.argv[1:3])
assert len(a)==len(b)==16384
assert hashlib.sha256(a).hexdigest()=="d65fff2a35a2f8b2aa39ce889f838dae27f9df9624ac5867c93d12e1af4477ff"
assert a[0x2d8:0x2e2]==bytes.fromhex("24 80 ea a9 24 85 08 c8 c4 e4")
assert b[0x2d8:0x2e2]==bytes.fromhex("24 80 a9 24 c8 c4 e4 85 08 ea")
poses={0x6c3:[0x1e,0x1e,0x7e,0x58,0x18,0x66],0x727:[0x1e,0x1e,0x3f,0x1b,0x1c,0x30]}
allowed=set(range(0x2d8,0x2e2))
for addr,rows in poses.items():
    expected=bytes(x for y in rows for x in (y,y))
    assert b[addr:addr+12]==expected
    allowed.update(range(addr,addr+12))
changed=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
assert changed and set(changed)<=allowed, [hex(i) for i in changed if i not in allowed]
print(json.dumps(dict(sha256=hashlib.sha256(b).hexdigest(),changed_bytes=len(changed),changed_offsets=[hex(i) for i in changed],banks_1_2_3_identical=a[4096:]==b[4096:]),indent=2))
