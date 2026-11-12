"""Compare prefix repaint and suffix erase with the same dual-map cache."""
import json
from pathlib import Path
import runpy
import sys

t2r = Path(sys.argv[1])
sys.argv = [str(t2r / 'bench.py'), *sys.argv[2:]]
r = runpy.run_path(str(t2r / 'bench.py'))
o, k, f, grid = (r[name] for name in ('o', 'k', 'f', 'grid'))
variants = {label: r['image'](binary)
            for label, binary in (('prefix', 'prefix'), ('suffix', 'known-r'))}


def measure(paths, owner, depth, variant):
    cpu = k['machine'](paths)
    code, labels = variants[variant]
    start, done = labels['Start'], labels['Done']
    assert start + len(code) <= 0x8200
    cpu.memory[start:start+len(code)] = code
    for i, (column, _) in enumerate(grid.eligible):
        cpu.memory[0x8400+i] = column
    path = paths[owner]
    other = paths[1-owner]
    bitmap = f['bitmap']
    selected = bitmap(grid, [path])
    untouched = bitmap(grid, [other])
    cpu.memory[0x90:0xA7] = selected
    cpu.memory[0xA7:0xBE] = untouched
    records = o['records'](path)
    if variant == 'suffix':
        records = [b for i in range(len(records)-4, -1, -3) for b in records[i:i+3]] + [255]
    cpu.memory[0x8200:0x8200+len(records)] = bytes(records)
    target = path[depth]
    cpu.memory[0x81] = grid.index[target]
    cpu.memory[0xE3] = 0
    cut = f['run'](cpu, start, done)
    assert cpu.memory[0x85] == 1
    assert cpu.memory[0x90:0xA7] == bitmap(grid, [path[:depth]])
    assert cpu.memory[0xA7:0xBE] == untouched
    left, top, _, _ = grid.rects[target]
    cache, _ = f['cache'](cpu, k['cache'], grid, [path[:depth], other],
                          [(left-8, top), (left-8, top), (left, top+1)],
                          (depth % 4, (depth + 3) % 4))
    return cut, cache


def manhattan(a, b):
    return sum(abs(x-y) for x, y in zip(a, b))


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
        for owner, path in enumerate(paths):
            for depth, target in enumerate(path):
                prefix, cache = measure(paths, owner, depth, 'prefix')
                suffix, same_cache = measure(paths, owner, depth, 'suffix')
                assert cache == same_cache
                use_prefix = manhattan(path[0], target) < manhattan(path[-1], target)
                rows.append(dict(owner=owner, depth=depth, cache=cache, prefix=prefix+cache,
                                 suffix=suffix+cache, best=min(prefix, suffix)+cache,
                                 distance_choice=(prefix if use_prefix else suffix)+cache))
        results.append(dict(lengths=list(map(len, paths)), rows=rows))
    print(json.dumps(dict(code_bytes={k: len(v[0]) for k, v in variants.items()},
                          results=results), indent=2))


if __name__ == '__main__':
    main()
