"""Compare a 4-byte owner filter plus exact fallback, on T2O's fixtures."""
import itertools
import json
from pathlib import Path
import runpy
import sys

t2q, t2o, t2e, bins = map(Path, (sys.argv[1], sys.argv[2], sys.argv[4], sys.argv[-1]))
sys.argv = [str(t2o / 'bench.py'), *sys.argv[3:]]
o = runpy.run_path(str(t2o / 'bench.py'))
sys.argv = [str(t2q / 'bench.py'), str(t2e)]
q = runpy.run_path(str(t2q / 'bench.py'))
k, f, grid, g = (o[key] for key in ('k', 'f', 'grid', 'g'))


def image(name):
    code = (bins / (name + '.bin')).read_bytes()
    symbols = {fields[0]: int(fields[1], 16)
               for line in (bins / (name + '.sym')).read_text().splitlines()
               if len(fields := line.split()) >= 2 and len(fields[1]) == 4
               and all(c in '0123456789abcdef' for c in fields[1])}
    return code, symbols


summary, lookup = image('summary-r')
known, erase = image('known-r')
assert erase['Start'] + len(known) <= 0x8400


def measure(paths, target, force_overlap):
    owner = next(i for i, path in enumerate(paths) if target in path)
    cpu = k['machine'](paths)
    g['install_tables'](cpu.memory)
    cpu.memory[erase['Start']:erase['Start']+len(known)] = known
    cpu.memory[lookup['Lookup']:lookup['Lookup']+len(summary)] = summary
    locate = q['layouts']['tile_3x5']
    for i, (x, y) in enumerate(grid.eligible):
        tile = locate(x, y)
        cpu.memory[0x8400+i] = x
        cpu.memory[0x8600+i] = tile // 8
        cpu.memory[0x8700+i] = 1 << (tile % 8)
    for i, path in enumerate(paths):
        flags = 0
        for point in path:
            flags |= 1 << locate(*point)
        if force_overlap:
            flags |= 1 << locate(*target)
        cpu.memory[0xA7+2*i:0xA9+2*i] = flags.to_bytes(2, 'little')
    cpu.memory[0x90:0xA7] = f['bitmap'](grid, paths)
    cpu.memory[0x81] = cpu.y = grid.index[target]
    stack = cpu.sp
    sentinel = 0x8F00
    cpu.sp = 0xFD
    cpu.memory[0x1FE:0x200] = (sentinel-1).to_bytes(2, 'little')
    lookup_cycles = f['run'](cpu, lookup['Lookup'], sentinel)
    cpu.sp = stack
    if cpu.a == 2:
        fallback = o['measure'](paths, target, [o['records'](path) for path in paths])
        return 'fallback', lookup_cycles + fallback['total']
    assert cpu.a == owner
    records = o['records'](paths[owner])
    reverse = b''.join(bytes(records[i:i+3]) for i in range(len(records)-4, -1, -3)) + b'\xff'
    cpu.memory[0x8200:0x8200+len(reverse)] = reverse
    cpu.memory[0xE3] = 0
    cut = f['run'](cpu, erase['Start'], erase['Done'])
    assert cpu.memory[0x85]
    depth = paths[owner].index(target)
    expected = [path[:depth] if i == owner else path for i, path in enumerate(paths)]
    assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, expected)
    left, top, _, _ = grid.rects[target]
    cache, _ = f['cache'](cpu, g['cache_g'], grid, expected,
                          [(left-8, top), (left-8, top), (left, top+1)],
                          (depth % 4, (depth + 3) % 4))
    return 'direct', lookup_cycles + cut + cache


def main():
    t2d = f['baseline'].t2d
    long = max((t2d.long_grow(grid, seed, 500) for seed in range(1, 33)),
               key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650) for seed in range(33, 97)),
                 key=lambda item: max(map(len, item[1])))[1]
    peak = json.loads((o['t2m'] / 'results.json').read_text())['results'][0]['peak']['paths']
    peak = [[tuple(cell) for cell in path] for path in peak]
    results = []
    for paths in (long, longer, peak):
        rows = []
        for cell in itertools.chain.from_iterable(paths):
            kind, total = measure(paths, cell, False)
            forced_kind, forced = measure(paths, cell, True)
            assert forced_kind == 'fallback'
            rows.append(dict(cell=cell, route=kind, total=total, forced_fallback=forced))
        results.append(dict(lengths=list(map(len, paths)), rows=rows))
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
