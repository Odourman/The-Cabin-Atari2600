"""Build A2 and each bitmap-only alternative twice with native DASM."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = 'b25a51763ea327c283b86261545b18e341b179a0b59087a3da99924a2249a99d'
poses = json.loads((HERE / 'poses.json').read_text())
out = Path(sys.argv[1]).resolve()
source = HERE.parents[1] / 'fullgame'
selected = set(sys.argv[2:] or poses) | {'A2'}
assert selected <= poses.keys()
results = {}
for variant, raw in poses.items():
    if variant not in selected:
        continue
    dest = out / variant
    work = dest / 'fullgame'
    work.mkdir(parents=True, exist_ok=True)
    for file in source.iterdir():
        if file.is_file():
            shutil.copyfile(file, work / file.name)
    parsed = [[int(v, 16) for v in rows] for rows in raw]
    cfg = json.loads((work / 'monster_size.json').read_text())
    assert (cfg['height'], cfg['scale'], cfg['opaque_bounds']) == (16, 2, [5, 12])
    assert len(parsed) == 2 and all(len(p) == 8 for p in parsed)
    for index, rows in enumerate(parsed, 5):
        path = work / f'monster_pose{index}.inc'
        old = path.read_text()
        assert old.count('byte ') == 1
        data = ','.join(f'${n:02X}' for n in rows for _ in range(2))
        path.write_text(re.sub(r'(byte ).*', lambda m: m[1]+data, old))
    cfg['poses'] = parsed
    (work / 'monster_size.json').write_text(json.dumps(cfg, indent=2)+'\n')
    rom = work / 'build/TheCabin_NTSC_F6.bin'
    with (dest / 'build.log').open('w') as log:
        subprocess.run(['sh', str(work/'build.sh')], stdout=log, stderr=subprocess.STDOUT, check=True)
        a = rom.read_bytes()
        subprocess.run(['sh', str(work/'build.sh')], stdout=log, stderr=subprocess.STDOUT, check=True)
    assert a == rom.read_bytes() and len(a) == 16384
    digest = hashlib.sha256(a).hexdigest()
    sym = (work / 'build/bank0.sym').read_text()
    addresses = [int(re.search(fr'^Sprite{i}\s+([0-9a-f]+)', sym, re.M | re.I)[1],16)-0xf000 for i in (5,6)]
    for address, rows in zip(addresses, parsed):
        assert a[address:address+16] == bytes(v for v in rows for _ in range(2))
    if variant == 'A2':
        assert digest == BASE
        base = a
        base_addresses = addresses
    assert addresses == base_addresses
    diff = [i for i, (x, y) in enumerate(zip(base, a)) if x != y]
    # Guarantees exactly the original program, kernel, addresses and data outside the two art tables.
    assert set(diff) <= {addr+i for addr in addresses for i in range(16)}
    geometry = []
    for rows in parsed:
        positions = [(i,j) for j,row in enumerate(rows) for i in range(8) if row & (128>>i)]
        xs,ys = zip(*positions)
        geometry.append(dict(width=2*(max(xs)-min(xs)+1), height=2*(max(ys)-min(ys)+1),
                             pixels=len(positions)*4, bitmap_cells=len(positions)))
        assert min(xs)==2 and max(xs)==5 and min(ys)==0 and max(ys)==7
    if variant != 'A2':
        assert parsed[0][:5] == parsed[1][:5], variant
        assert all(g['pixels']>=floor for g,floor in zip(geometry,(68,64)))
    results[variant] = dict(sha256=digest, bytes_changed=len(diff), offsets=diff,
                            sprite_offsets=addresses, bitmap=raw, geometry=geometry)
    shutil.copyfile(rom, dest / 'TheCabin_NTSC_F6.bin')
(out / 'builds.json').write_text(json.dumps(results,indent=2)+'\n')
