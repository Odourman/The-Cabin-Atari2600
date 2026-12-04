#!/usr/bin/env python3
"""Regenerate VERIFICATION FINAL joint.bin exactly, from archived HEALTH seed."""
import sys,itertools,hashlib
from pathlib import Path
src=Path(sys.argv[1]).read_bytes()[:117];assert len(src)==117
out=[]
for m,s,a,t in itertools.product((11,12,13,99),(0,59),range(8),range(0,32,8)):
 b=bytearray(src)
 for off,v in [(0xc2,m),(0xc3,s),(0xc4,59),(0x97,a),(0x99,a),(0x96,t),(0xf4,64)]:b[off-128]=v
 out.append(b)
raw=b''.join(out);assert hashlib.sha256(raw).hexdigest()=='6a1d28b361abb366a9bb6fecbdfc35dc2efa7f626fa6939a97c82bb2af8286dc'
Path(sys.argv[2]).write_bytes(raw)
