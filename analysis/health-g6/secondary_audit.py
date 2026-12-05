"""Measure fresh controller-only traces and validate ROM capacity and prefix bounds."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import re
import sys

source, output = map(Path, sys.argv[1:3])
output.mkdir(parents=True, exist_ok=True)
root = source / "build"
bank_ends = (0xff1c, 0xff59, 0xfeef, 0xff6e)
capacity = []
for bank, end in enumerate(bank_ends):
    rom = (root / f'bank{bank}.bin').read_bytes()
    assert len(rom) == 4096 and set(rom[end-0xf000:0xf70]) == {0xff}
    assert int.from_bytes(rom[-4:-2], 'little') >= 0xf000
    capacity.append(dict(bank=bank, end=hex(end), tail=0xff70-end))
bank1 = (root / 'bank1.bin').read_bytes()
assert bank1[0xc9:0xd8] == bytes([0xea])*15
sym = {}
for bank in (1, 2):
    sym.update({k:int(v,16) for k,v in re.findall(r'^(\w+)\s+([0-9a-f]{4})\s', (root / f'bank{bank}.sym').read_text(), re.M)})
assert sym['PairLo'] == 0xf023 and sym['PairEnd'] == 0xfba3
catalog = json.loads((source / 'catalog.json').read_text())['paths']
envelope = [max((x for x,y in p if 4 <= y <= 6), default=0) for p in catalog]
assert envelope[2] == 8 and envelope[8] == 7
# Prove the bound for generated prefix and full spans used by the frozen assembler.
def find_table(name, count):
    addr = sym[name]-0xf000
    return bank1[addr:addr+count]
full = find_table('FullRows',256)
right = find_table('SpanHi',150)
plo,phi = find_table('PrefixLo',16),find_table('PrefixHi',16)
checks = 0
for i,path in enumerate(catalog):
    start = (phi[i]*256 + plo[i])-0xf000
    for j,(_,y) in enumerate(path):
        if 4 <= y <= 6:
            assert right[bank1[start+j]] <= envelope[i]
            checks += 1
    for y in range(4,7):
        assert right[full[i*16+y]] <= envelope[i]
        checks += 1
# Initial MoveGirl's speed table uses the unmodified high nibble.
b3 = (root / 'bank3.bin').read_bytes()
s3 = {k:int(v,16)-0xf000 for k,v in re.findall(r'^(\w+)\s+([0-9a-f]{4})\s', (root/'bank3.sym').read_text(), re.M)}
for i in range(16):
    assert (b3[s3['AimTable']+i] == 255) == all(b3[s3[a]+i] == 0 for a in ('DXHigh','DXLow','DYHigh','DYLow'))
runs = {}
for folder in sorted((output.parent/'natural-probe').glob('*')):
    if not (folder/'polls.json').exists():
        continue
    polls = json.loads((folder/'polls.json').read_text())
    complete = [p for n,p in polls.items() if int(n)>=5 and len(p['polls'])==2]
    ctl = (folder/'actual-input.bin').read_bytes()
    assert len(ctl)%2 == 0
    frames = Counter(int(f['scanlines']) for f in complete)
    beam = {r: Counter() for r in (13,14,15,27,28)}
    visible = False
    for l in (folder/'tia.log').open():
        if l.startswith('CABIN_BLANK,'):
            visible = l.split(',')[1] == '0'
        if visible and l.startswith('VERIFY_TIA_UPDATED,'):
            r,v,cy,clk = map(int,l.split(',')[1:])
            if r in beam: beam[r][clk]+=1
    runs[folder.name] = dict(frames=frames, max_vb=max(f['polls'][0][1] for f in complete),
        max_os=max(f['polls'][1][1] for f in complete), bit7=sum(bool(p[3]&128) for f in complete for p in f['polls']),
        active_modes=Counter(v for tag,v in zip(ctl[0::2],ctl[1::2]) if tag==83),
        fire_values=Counter(v for tag,v in zip(ctl[0::2],ctl[1::2]) if tag==70),
        player_positions=len({bytes.fromhex(f['ram'])[12:14] for f in complete}),beam_writes=beam)
with gzip.open(output.parent/'p0/release.instructions.csv.gz','rt') as f:
    rows = list(csv.DictReader(f))
visited = [int(a['y']) for a in rows if int(a['frame'])==1 and 200<=int(a['line'])<=262 and int(a['bank'])==1 and int(a['pc'])==sym['RectRow']]
assert visited == [5,6,4,5,6,5,6]
result = dict(capacity=capacity, bank1_pad=15, retired_pair_bytes=sym['PairEnd']-sym['PairLo'],
    center_band_col_max=envelope, assembled_prefix_checks=checks, low_risk_qy_cycles=3*len(visited),
    witness_rect_rows=visited, controller_runs=runs)
(output/'secondary.json').write_text(json.dumps(result,indent=2))
