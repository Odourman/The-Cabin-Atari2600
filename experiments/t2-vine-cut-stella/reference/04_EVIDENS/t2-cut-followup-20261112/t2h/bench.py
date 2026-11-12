"""Measure hit-cell lookup, both bitmap updates, and the T2G cache."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

t2e, t2f, t2g, binaries = map(lambda p: Path(p).resolve(), sys.argv[1:5])
sys.argv = [str(t2g / 'bench.py'), str(t2e), str(t2f), str(binaries)]
g = runpy.run_path(str(t2g / 'bench.py'))
f = g['previous']
grid = g['grid']
cut_code = g['cut_code']
cache_code = g['cache_g']
code = (binaries / 'cut-h.bin').read_bytes()
symbols = {}
for line in (binaries / 'cut-h.sym').read_text().splitlines():
    fields = line.split()
    if len(fields) >= 2 and len(fields[1]) == 4 and all(c in '0123456789abcdef' for c in fields[1]):
        symbols[fields[0]] = int(fields[1], 16)
assert len(code) == symbols['End'] - symbols['Find']
assert f['CACHE_ORIGIN'] + len(cache_code) <= symbols['Find']
assert symbols['End'] <= 0xFC00


def machine(paths):
    cpu = g['machine'](paths)
    cpu.memory[symbols['Find']:symbols['End']] = code
    return cpu


def run(cpu, start, end):
    return f['run'](cpu, symbols[start], symbols[end])


def measure(paths, owner, depth):
    cell = paths[owner][depth]
    expected = [p[:] for p in paths]
    expected[owner] = expected[owner][:depth]
    left, top, _, _ = grid.rects[cell]
    positions = [(left-8, top), (left-8, top), (left, top+1)]
    directions = (depth % 4, (depth + 3) % 4)
    timings = {}
    for method in ('erase', 'rebuild'):
        cpu = machine(paths)
        cpu.memory[0x81] = grid.index[cell]
        find = run(cpu, 'Find', 'FindDone')
        assert (cpu.memory[0x80], cpu.memory[0x8E]) == (owner, depth)
        assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, paths)
        if method == 'erase':
            erase_paths = [p[:] for p in paths]
            update = f['cut'](cpu, grid, cut_code, erase_paths, owner, depth)
        else:
            update = run(cpu, 'Rebuild', 'RebuildDone')
        assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, expected)
        assert list(cpu.memory[0x84:0x86]) == list(map(len, expected))
        assert list(cpu.memory[0x82:0x84]) == [grid.index[p[-1]] if p else 255 for p in expected]
        assert cpu.memory[0xA7:0xD5] == f['pack'](grid, paths)
        cache, _ = f['cache'](cpu, cache_code, grid, expected, positions, directions)
        timings[method] = dict(find=find, update=update, cache=cache, total=find+update+cache)
    return timings


def main():
    t2d = f['baseline'].t2d
    short = [
        [(13,r) for r in range(3)] + [(c,2) for c in range(12,8,-1)] + [(9,r) for r in range(3,11)],
        [(13,r) for r in range(12,9,-1)] + [(c,10) for c in range(14,18)] + [(17,r) for r in range(9,1,-1)],
    ]
    long = max((t2d.long_grow(grid, seed, 500)
                for seed in range(1, 33)), key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650)
                  for seed in range(33, 97)), key=lambda item: max(map(len, item[1])))[1]
    rows = []
    misses = 0
    for paths in (short, long, longer, [[], []]):
        for owner, path in enumerate(paths):
            for depth in range(len(path)):
                rows.append(dict(lengths=list(map(len, paths)), owner=owner, depth=depth,
                                 **measure(paths, owner, depth)))
        occupied = set(paths[0]) | set(paths[1])
        cpu = machine(paths)
        for cell in range(256):
            if cell < len(grid.eligible) and grid.eligible[cell] in occupied:
                continue
            cpu.memory[0x81] = cell
            run(cpu, 'Find', 'FindDone')
            assert cpu.memory[0x80] == 255
            assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, paths)
            misses += 1
    t2g_rows = json.loads((t2g / 'results.json').read_text())['rows'][:len(rows)]
    for row, ref in zip(rows, t2g_rows, strict=True):
        assert row['erase']['update'] == ref['cut']
        assert row['erase']['cache'] == row['rebuild']['cache'] == ref['new_cache']
    print(json.dumps(dict(code_bytes=len(code), code_sha256=hashlib.sha256(code).hexdigest(),
                          misses=misses, rows=rows), indent=2))


if __name__ == '__main__':
    main()
