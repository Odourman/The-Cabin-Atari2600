#!/usr/bin/env python3
"""Independent bounded 6502 CPU differential for the isolated HStrip candidate.

Run: python3 ci/f650_hstrip_cpu_equivalence.py BASE_BUILD CANDIDATE_BUILD
The assembly ROM must be compiled separately from exact pinned base and candidate.
This is NOT whole-Stella timing, a proof of instant cutting, or Verification II.
"""
from __future__ import annotations
from pathlib import Path
from py65.devices.mpu6502 import MPU
import collections
import hashlib
import json
import random
import re
import sys

base, candidate = map(Path, sys.argv[1:3])
def load(folder):
    rom = (folder/"bank2.bin").read_bytes()
    assert len(rom)==4096
    syms = {}
    for line in (folder/"bank2.sym").read_text().splitlines():
        match = re.match(r"^(\w+)\s+([0-9a-fA-F]{4})", line)
        if match: syms[match.group(1)] = int(match.group(2), 16)
    for key in ("DirStrip","V0","V1","VineMap","RowOfY","AxePresence0"):
        assert key in syms,key
    return rom,syms
olds, olda = load(base)
news, newa = load(candidate)
assert olda["VineMap"] == newa["VineMap"]
rng = random.Random(20261110)
case_counts=collections.Counter()
cycles=collections.defaultdict(list)
def run(rom, addr, px,py,direction,bytes30):
    m=MPU()
    m.memory[0xf000:0x10000]=rom
    m.memory[addr["VineMap"]:addr["VineMap"]+30]=bytes30
    m.memory[addr["V0"]]=px
    m.memory[addr["V1"]]=py
    m.a=direction
    m.x=3
    m.sp=255
    m.stPushWord(0x1ff)
    m.pc=addr["DirStrip"]
    for _ in range(400):
        m.step()
        if m.pc==0x200:
            return (m.a,m.x,m.memory[addr["V0"]],m.memory[addr["V1"]]),m.processorCycles
    raise AssertionError(("Did not RTS",px,py,direction))
def check(label,px,py,direction,bytes30):
    if not 0<=px<=255 or not 0<=py<=243: return
    (a,ca),(b,cb)=run(olds,olda,px,py,direction,bytes30),run(news,newa,px,py,direction,bytes30)
    assert a==b, ("MISMATCH",label,px,py,direction,a,b,bytes30.hex())
    case_counts[label]+=1
    if direction in (2,3):
        cycles[(label,direction)].append([ca,cb])
zero=bytes(30)
allbits=bytes([255]*30)
for px in range(28,125,3):
    for py in range(46,135,5):
        for direction in range(4):
            check("empty",px,py,direction,zero)
            check("full",px,py,direction,allbits)
# Exhaustive single set-cell positions, including the two separate current regions,
# and the movement borders relevant to each cell and 8x12 actor dimensions.
for row in range(10):
    for col in range(14):
        row_top = (46+8*row) if row<5 else (106+8*(row-5))
        col_top=48+4*col
        for byte_index,mask in ((0,1<<col),) if col<8 else (((1,1<<(col-8+4)),) if col<12 else ((2,128>>(col-12)),)):
            buf=bytearray(30)
            buf[3*row+byte_index]=mask
            for px in sorted({max(28,min(124,col_top+dx)) for dx in (-12,-8,-7,-4,-1,0,1,3,4,7,8)}):
                for py in sorted({max(46,min(134,row_top+dy)) for dy in (-14,-12,-11,-7,-1,0,1,7,8,12)}):
                    for direction in (2,3):
                        check("singlebit",px,py,direction,buf)
for _ in range(2000):
    buf=bytearray(30)
    for r in range(10):
        for c in range(14):
            if rng.random()<rng.choice((.03,.15,.4,.7)):
                b=(0 if c<8 else 1 if c<12 else 2)
                bit=(1<<c if c<8 else 1<<(c-4) if c<12 else 128>>(c-12))
                buf[r*3+b] |= bit
    px=rng.randrange(28,125)
    py=rng.randrange(46,135)
    for direction in range(4):
        check("random",px,py,direction,buf)
stats={}
for k,v in cycles.items():
    vals=[o-n for o,n in v]
    stats[f"{k[0]}_{k[1]}"]={"n":len(v),"min_saved":min(vals),"max_saved":max(vals),
         "avg_saved":round(sum(vals)/len(vals),2),"regressions":sum(1 for x in vals if x<0)}
result={"status":"PASS","test_scope":"DirStrip actual bank2 6502, X and V0/V1 preserved",
    "cases":dict(case_counts),"total":sum(case_counts.values()),
    "base_bank2_sha256":hashlib.sha256(olds).hexdigest(),
    "candidate_bank2_sha256":hashlib.sha256(news).hexdigest(),
    "cycles_original_minus_candidate":stats,
    "limits":"Not the whole-ROM f650 replay, instant cut, sprite visibility, or hardware proof."}
print(json.dumps(result,indent=2))
Path("ci/f650-hstrip-results.json").write_text(json.dumps(result,indent=2)+"\n")
