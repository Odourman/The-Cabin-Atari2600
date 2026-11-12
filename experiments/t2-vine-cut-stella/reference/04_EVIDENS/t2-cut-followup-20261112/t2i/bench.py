"""Measure the two-map alternative on T2H's pinned fixture set."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

t2e, t2f, t2g, t2h, binaries = map(lambda p: Path(p).resolve(), sys.argv[1:6])
variant = sys.argv[6] if len(sys.argv) > 6 else 'i'
assert variant in ('i', 'j', 'k')
sys.argv = [str(t2h / 'bench.py'), str(t2e), str(t2f), str(t2g), str(binaries)]
h = runpy.run_path(str(t2h / 'bench.py'))
f, grid = h['f'], h['grid']
cut = (binaries / f'cut-{variant}.bin').read_bytes()
cache = (binaries / ('cache-k.bin' if variant == 'k' else 'cache-i.bin')).read_bytes()
symbols = {fields[0]: int(fields[1], 16)
           for line in (binaries / f'cut-{variant}.sym').read_text().splitlines()
           if len(fields := line.split()) >= 2 and len(fields[1]) == 4
           and all(c in '0123456789abcdef' for c in fields[1])}


def install_compact_tables(memory):
    for index, x in enumerate(range(33, 120)):
        memory[0xFC40 + index] = (max(x, 40) - 40) // 4
        memory[0xFC98 + index] = (min(x+7, 119) - 40) // 4
    for length in range(1, 4):
        for bit in range(8):
            masks = [0, 0]
            for offset in range(bit, bit+length):
                masks[offset // 8] |= 128 >> (offset % 8)
            index = (length-1)*8 + bit
            memory[0xF340 + index] = masks[0]
            memory[0xF358 + index] = masks[1]


def machine(paths):
    cpu = h['g']['machine'](paths)
    if variant == 'k':
        install_compact_tables(cpu.memory)
    cpu.memory[symbols['Start']:symbols['End']] = cut
    for start, path in zip((0x90, 0xA7), paths):
        cpu.memory[start:start+23] = f['bitmap'](grid, [path])
    return cpu


def validate(cpu, paths):
    assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, paths[:1])
    assert cpu.memory[0xA7:0xBE] == f['bitmap'](grid, paths[1:])
    assert list(cpu.memory[0x84:0x86]) == list(map(len, paths))
    assert list(cpu.memory[0x82:0x84]) == [grid.index[path[-1]] if path else 255 for path in paths]


def invoke(cpu, cell):
    cpu.memory[0x81] = cell
    stack = cpu.sp
    cycles = f['run'](cpu, symbols['Start'], symbols['Done'])
    assert cpu.sp == stack
    return cycles


def main():
    prior = json.loads((t2h / 'results.json').read_text())
    t2d = f['baseline'].t2d
    short = [
        [(13,r) for r in range(3)] + [(c,2) for c in range(12,8,-1)] + [(9,r) for r in range(3,11)],
        [(13,r) for r in range(12,9,-1)] + [(c,10) for c in range(14,18)] + [(17,r) for r in range(9,1,-1)],
    ]
    long = max((t2d.long_grow(grid, seed, 500)
                for seed in range(1, 33)), key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650)
                  for seed in range(33, 97)), key=lambda item: max(map(len, item[1])))[1]
    fixtures = {tuple(map(len, paths)): paths for paths in (short, long, longer)}
    results = []
    misses = 0
    for ref in prior['rows']:
        paths = fixtures[tuple(ref['lengths'])]
        owner, depth = ref['owner'], ref['depth']
        cell = paths[owner][depth]
        cpu = machine(paths)
        update = invoke(cpu, grid.index[cell])
        assert cpu.memory[0x80] == owner
        after = [path[:depth] if i == owner else path for i, path in enumerate(paths)]
        validate(cpu, after)
        left, top, _, _ = grid.rects[cell]
        positions = [(left-8, top), (left-8, top), (left, top+1)]
        directions = (depth % 4, (depth + 3) % 4)
        cached, _ = f['cache'](cpu, cache, grid, after, positions, directions)
        results.append(dict(lengths=ref['lengths'], owner=owner, depth=depth,
                            update=update, cache=cached, total=update+cached))
    for paths in (*fixtures.values(), [[], []]):
        cpu = machine(paths)
        cells = {grid.index[cell] for path in paths for cell in path}
        for index in range(256):
            if index not in cells:
                invoke(cpu, index)
                assert cpu.memory[0x80] == 255
                validate(cpu, paths)
                misses += 1
    doubles = []
    for paths in (short, long):
        for first in range(2):
            cpu = machine(paths)
            update = sum(invoke(cpu, grid.index[paths[who][0]]) for who in (first, 1-first))
            validate(cpu, [[], []])
            cached, _ = f['cache'](cpu, cache, grid, [[], []],
                                   [(72, 46), (72, 138), (80, 134)], (0, 3))
            doubles.append(dict(lengths=list(map(len, paths)), first=first,
                                update=update, cache=cached, total=update+cached))
    # Exercise every branch immediately after each two-cell window neck.
    window_branches = 0
    for owner in range(2):
        inward = 2 if owner == 0 else 3
        for branch in (0, 1, inward):
            paths = [[], []]
            for direction in (inward, inward, inward, branch):
                assert grid.grow(paths, owner, direction)
            cpu = machine(paths)
            assert invoke(cpu, grid.index[paths[owner][3]]) > 0
            paths[owner].pop()
            validate(cpu, paths)
            window_branches += 1
    audit = 0
    if variant == 'k':
        cpu = machine(long)
        for y in range(46, 135):
            for x in range(28, 125):
                f['cache'](cpu, cache, grid, long, [(x, y)] * 3, (x % 4, y % 4))
                audit += 6
    print(json.dumps(dict(anchor_queries=audit, cut_bytes=len(cut), cache_bytes=len(cache),
                          cut_sha256=hashlib.sha256(cut).hexdigest(),
                          cache_sha256=hashlib.sha256(cache).hexdigest(),
                          misses=misses, window_branches=window_branches, rows=results, doubles=doubles), indent=2))


if __name__ == '__main__':
    main()
