"""Benchmark direct ownership and traversal order for prepared segment lists."""
import itertools
import json
from pathlib import Path
import runpy
import sys

t2o, bins = Path(sys.argv[1]).resolve(), Path(sys.argv[-1]).resolve()
sys.argv = [str(t2o / 'bench.py'), *sys.argv[2:]]
o = runpy.run_path(str(t2o / 'bench.py'))
k, f, grid, g = (o[key] for key in ('k', 'f', 'grid', 'g'))
origin = 0x8000
variants = {}
for reverse in (0, 1):
    code = (bins / f'owner-{reverse}.bin').read_bytes()
    done = next(int(line.split()[1], 16)
                for line in (bins / f'owner-{reverse}.sym').read_text().splitlines()
                if line.startswith('Done '))
    assert origin + len(code) <= 0x8400
    variants[reverse] = code, done


def measure(paths, target, reverse):
    cpu = k['machine'](paths)
    g['install_tables'](cpu.memory)
    code, done = variants[reverse]
    cpu.memory[origin:origin+len(code)] = code
    for i, (column, _) in enumerate(grid.eligible):
        cpu.memory[0x8400+i] = column
    streams = [o['records'](path) for path in paths]
    if reverse:
        for owner, stream in enumerate(streams):
            records = [stream[i:i+3] for i in range(0, len(stream)-1, 3)]
            streams[owner] = list(itertools.chain.from_iterable(records[::-1])) + [255]
    payload = bytes(streams[0] + streams[1])
    cpu.memory[0x8200:0x8200+len(payload)] = payload
    cpu.memory[0x90:0xA7] = f['bitmap'](grid, paths)
    cpu.memory[0xA7:0xBE] = f['bitmap'](grid, paths[1:])
    cpu.memory[0xE4] = len(streams[0])
    cpu.memory[0x81] = grid.index[target]
    owner = next((i for i, path in enumerate(paths) if target in path), None)
    cycles = f['run'](cpu, origin, done)
    assert bool(cpu.memory[0x85]) == (owner is not None)
    expected = [path[:path.index(target)] if i == owner else path for i, path in enumerate(paths)]
    assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, expected)
    assert cpu.memory[0xA7:0xBE] == f['bitmap'](grid, expected[1:])
    left, top, _, _ = grid.rects[target]
    depth = paths[owner].index(target) if owner is not None else 0
    cache, _ = f['cache'](cpu, g['cache_g'], grid, expected,
                          [(left-8, top), (left-8, top), (left, top+1)],
                          (depth % 4, (depth + 3) % 4))
    return dict(locate_and_clear=cycles, cache=cache, total=cycles+cache)


def main():
    t2d = f['baseline'].t2d
    long = max((t2d.long_grow(grid, seed, 500) for seed in range(1, 33)),
               key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650) for seed in range(33, 97)),
                 key=lambda item: max(map(len, item[1])))[1]
    peak = json.loads((o['t2m'] / 'results.json').read_text())['results'][0]['peak']['paths']
    peak = [[tuple(cell) for cell in path] for path in peak]
    results = []
    baseline = json.loads((t2o / 'results.json').read_text())['results']
    for paths, reference in zip((long, longer, peak), baseline, strict=True):
        rows = []
        for owner, path in enumerate(paths):
            for depth, target in enumerate(path):
                forward = measure(paths, target, 0)
                reverse = measure(paths, target, 1)
                original = reference['rows'][len(rows)]
                assert original['cell'] == list(target)
                assert original['cache'] == forward['cache'] == reverse['cache']
                rows.append(dict(owner=owner, depth=depth, original=original['total'],
                                 forward=forward, reverse=reverse))
        missing = next(p for p in grid.eligible if all(p not in path for path in paths))
        results.append(dict(lengths=list(map(len, paths)), rows=rows,
                            misses=[measure(paths, missing, v) for v in (0, 1)]))
    print(json.dumps(dict(code_bytes=[len(code) for code, _ in variants.values()],
                          results=results), indent=2))


if __name__ == '__main__':
    main()
