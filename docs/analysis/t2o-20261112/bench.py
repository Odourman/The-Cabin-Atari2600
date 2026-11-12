"""Measure an optimistic segment-addressed suffix commit using T2N fixtures."""
import itertools
import json
from pathlib import Path
import runpy
import sys

t2n, t2m, bins = map(lambda p: Path(p).resolve(), (sys.argv[1], sys.argv[7], sys.argv[8]))
sys.argv = [str(t2n / 'bench.py'), *sys.argv[2:]]
n = runpy.run_path(str(t2n / 'bench.py'))
k, f, grid = n['k'], n['f'], n['grid']
g = k['h']['g']
origin = 0x8000
code = (bins / 'segments.bin').read_bytes()
done = next(int(line.split()[1], 16) for line in (bins / 'segments.sym').read_text().splitlines()
            if line.startswith('Done '))
assert origin + len(code) <= 0x8100


def records(path):
    if not path:
        return [255]
    result = [grid.index[path[0]]] * 2 + [0]
    pairs = ((a, b) for a, b in zip(path, path[1:]))
    for delta, segment in itertools.groupby(pairs, key=lambda edge: (
        edge[1][0]-edge[0][0], edge[1][1]-edge[0][1]
    )):
        ends = [grid.index[b] for _, b in segment]
        result.extend((min(ends), max(ends), f['baseline'].t2d.D.index(delta)))
    return result + [255]


def measure(paths, target, streams):
    cpu = k['machine'](paths)
    g['install_tables'](cpu.memory)
    cpu.memory[origin:origin+len(code)] = code
    for i, (column, _) in enumerate(grid.eligible):
        cpu.memory[0x8100+i] = column
    payload = bytes(streams[0] + streams[1])
    assert len(payload) <= 256
    cpu.memory[0x8200:0x8200+len(payload)] = payload
    cpu.memory[0x90:0xA7] = f['bitmap'](grid, paths)
    cpu.memory[0x81] = grid.index[target]
    owner = next((i for i, path in enumerate(paths) if target in path), None)
    actual = None
    cycles = 0
    for i, offset in enumerate((0, len(streams[0]))):
        cpu.memory[0xE3] = offset
        cycles += f['run'](cpu, origin, done)
        if cpu.memory[0x85]:
            actual = i
            break
    assert actual == owner
    expected = [path[:path.index(target)] if i == owner else path for i, path in enumerate(paths)]
    assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, expected)
    left, top, _, _ = grid.rects[target]
    depth = paths[owner].index(target) if owner is not None else 0
    cache, _ = f['cache'](cpu, g['cache_g'], grid, expected,
                          [(left-8, top), (left-8, top), (left, top+1)],
                          (depth % 4, (depth + 3) % 4))
    return dict(cell=list(target), locate_and_clear=cycles, cache=cache, total=cycles+cache)


def main():
    t2d = f['baseline'].t2d
    long = max((t2d.long_grow(grid, seed, 500) for seed in range(1, 33)),
               key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650) for seed in range(33, 97)),
                 key=lambda item: max(map(len, item[1])))[1]
    peak = json.loads((t2m / 'results.json').read_text())['results'][0]['peak']['paths']
    peak = [[tuple(cell) for cell in path] for path in peak]
    results = []
    for paths in (long, longer, peak):
        streams = [records(path) for path in paths]
        rows = [measure(paths, target, streams) for target in itertools.chain.from_iterable(paths)]
        missing = next(p for p in grid.eligible if all(p not in path for path in paths))
        miss = measure(paths, missing, streams)
        results.append(dict(lengths=list(map(len, paths)), bytes=list(map(len, streams)),
                            miss=miss, rows=rows))
    print(json.dumps(dict(code_bytes=len(code), results=results), indent=2))


if __name__ == '__main__':
    main()
