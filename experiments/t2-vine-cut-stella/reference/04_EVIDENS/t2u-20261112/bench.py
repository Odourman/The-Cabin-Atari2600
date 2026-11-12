"""One-byte reverse run tokens on the T2S workload."""
import itertools
import json
from pathlib import Path
import runpy
import sys

t2s = Path(sys.argv[1])
sys.argv = [str(t2s / 'bench.py'), *sys.argv[2:]]
s = runpy.run_path(str(t2s / 'bench.py'))
k, f, grid, o = (s[name] for name in ('k', 'f', 'grid', 'o'))
code, labels = s['r']['image']('stream')
directions = f['baseline'].t2d.D


def tokens(path):
    result = []
    for delta, edges in itertools.groupby(zip(path, path[1:]), key=lambda ab: (
        ab[1][0]-ab[0][0], ab[1][1]-ab[0][1]
    )):
        length = sum(1 for _ in edges)
        assert 0 < length < 64
        result.append((directions.index(delta)<<6) | length)
    return bytes(result[::-1] + ([1] if path else []) + [0])


def measure(paths, owner, depth):
    cpu = k['machine'](paths)
    path, other = paths[owner], paths[1-owner]
    untouched = f['bitmap'](grid, [other])
    cpu.memory[0x90:0xA7] = f['bitmap'](grid, [path])
    cpu.memory[0xA7:0xBE] = untouched
    cpu.memory[labels['Start']:labels['Start']+len(code)] = code
    assert labels['Start'] + len(code) <= 0x8200
    for i, (x, y) in enumerate(grid.eligible):
        cpu.memory[0x8400+i] = x-3
        cpu.memory[0x8500+i] = y
    stream = tokens(path)
    cpu.memory[0x8200:0x8200+len(stream)] = stream
    target = path[depth]
    cpu.memory[0x81] = grid.index[target]
    cpu.memory[0xE3] = grid.index[path[-1]]
    elapsed = f['run'](cpu, labels['Start'], labels['Done'])
    assert cpu.memory[0x85] == 1
    assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, [path[:depth]])
    assert cpu.memory[0xA7:0xBE] == untouched
    left, top, _, _ = grid.rects[target]
    cache, _ = f['cache'](cpu, k['cache'], grid, [path[:depth], other],
                          [(left-8, top), (left-8, top), (left, top+1)],
                          (depth % 4, (depth + 3) % 4))
    return elapsed, cache


def main():
    t2d = f['baseline'].t2d
    long = max((t2d.long_grow(grid, seed, 500) for seed in range(1, 33)),
               key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650) for seed in range(33, 97)),
                 key=lambda item: max(map(len, item[1])))[1]
    peak = json.loads((o['t2m'] / 'results.json').read_text())['results'][0]['peak']['paths']
    peak = [[tuple(cell) for cell in path] for path in peak]
    results = []
    reference = json.loads((t2s / 'results.json').read_text())['results']
    for paths, ref in zip((long, longer, peak), reference, strict=True):
        rows = []
        for old in ref['rows']:
            erase, cache = measure(paths, old['owner'], old['depth'])
            assert cache == old['cache']
            rows.append(dict(owner=old['owner'], depth=old['depth'], erase=erase,
                             cache=cache, total=erase+cache, t2s_suffix=old['suffix']))
        results.append(dict(lengths=list(map(len, paths)), stored_bytes=list(map(lambda p: len(tokens(p)), paths)),
                            rows=rows))
    print(json.dumps(dict(code_bytes=len(code), results=results), indent=2))


if __name__ == '__main__':
    main()
