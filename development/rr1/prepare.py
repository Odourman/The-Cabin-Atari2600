#!/usr/bin/env python3
"""RR1 exact archive -> separate source tree. No active byte edits."""
from pathlib import Path
import sys,tarfile,hashlib,subprocess,re,json
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='fe7de3ee5f084e41db3a314b2c8e545c6ef17fd0b7bdad06e85378f09e309386'
with tarfile.open(src) as t:t.extractall(out,filter='data')
p=out/'fullgame/pair.inc';s=p.read_text();assert s.count('        include "pair_data.inc"')==1
p.write_text(s.replace('        include "pair_data.inc"','''; RR1: reserved legacy pair tables (no live data/code).
        if * != $F023
        err
        endif
RR1PairReserved
        ds $FBA3-*,$00
RR1PairReservedEnd'''))
p=out/'fullgame/generate.py';s=p.read_text();assert s.count("emit('Starts',start)")==1
p.write_text(s.replace("emit('Starts',start)","('''; RR1: reserved legacy Starts table; retain historical start in catalog.json.\n        if * != $F43C\n        err\n        endif\nRR1StartsReserved\n        ds 256,$00\nRR1StartsReservedEnd\n        if * != $F53C\n        err\n        endif\n''')"))
