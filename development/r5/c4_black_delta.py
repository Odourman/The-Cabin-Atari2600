from pathlib import Path
import sys,hashlib,json
a,b=[Path(p).read_bytes() for p in sys.argv[1:]]
assert len(a)==len(b)==16384
assert hashlib.sha256(a).hexdigest()=="083debdbd22d01986bdb9d99ce569a12f64cd59bdf3b844490dc8e64a32f7b6d"
off=3*4096+0x59d
assert a[off:off+6]==bytes.fromhex('66 66 66 68 6a 6a')
assert b[off:off+6]==bytes(6)
assert [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]==list(range(off,off+6))
print(json.dumps({'sha256':hashlib.sha256(b).hexdigest(),'changed_bytes':6,'offset':hex(off),'banks0_1_2_identical':True}))
