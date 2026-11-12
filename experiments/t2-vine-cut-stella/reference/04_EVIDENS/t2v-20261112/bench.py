"""T2K transaction with real JSR/RTS and persistent cut/grow sequences."""
import json
from pathlib import Path
import random
import runpy
import sys

t2e, t2f, t2g, t2h, t2i, bins = map(Path, sys.argv[1:7])
union = len(sys.argv) > 7 and sys.argv[7] == 'union'
sys.argv = [str(t2i / 'bench.py'), *map(str, (t2e, t2f, t2g, t2h, bins)), 'k']
k = runpy.run_path(str(t2i / 'bench.py'))
f, grid = k['f'], k['grid']


def image(name):
    code = (bins / (name+'.bin')).read_bytes()
    labels = {p[0]: int(p[1], 16) for l in (bins / (name+'.sym')).read_text().splitlines()
              if len(p := l.split()) >= 2 and len(p[1]) == 4
              and all(c in '0123456789abcdef' for c in p[1])}
    return code, labels


code, labels = image('transaction-union' if union else 'transaction')


def machine(paths):
    cpu = k['machine'](paths)
    cpu.memory[0x8000:0x8000+len(code)] = code
    # Replace only the terminal sentinel. The existing code fragments
    # otherwise execute unchanged as ordinary subroutines.
    if union:
        g = k['h']['g']
        g['install_tables'](cpu.memory)
        cpu.memory[0x90:0xA7] = f['bitmap'](grid, paths)
        cut, symbols = image('union')
        origin = symbols['Start']
        cpu.memory[origin:origin+len(cut)] = cut
        cpu.memory[symbols['Done']] = 0x60
        cache = g['cache_g']
    else:
        cpu.memory[k['symbols']['Done']] = 0x60
        cache = k['cache']
    origin = f['CACHE_ORIGIN']
    cpu.memory[origin:origin+len(cache)] = cache
    cpu.memory[origin+len(cache)] = 0x60
    return cpu


def transaction(cpu, paths, grow, target, owner, depth):
    x, y, _, _ = grid.rects[target]
    actors = [(x-8, y), (x-8, y), (x, y+1)]
    dirs = (depth % 4, (depth+3) % 4)
    cpu.memory[0xD5:0xD8] = bytes(a for a, _ in actors)
    cpu.memory[0xD8:0xDB] = bytes(b for _, b in actors)
    cpu.memory[0xDB:0xDD] = bytes(dirs)
    if grow:
        cpu.memory[0xE3] = grid.index[target]
        cpu.memory[0xE4] = owner
        entry, done = 'GrowAndCache', 'GrowDone'
    else:
        cpu.memory[0x8E:0x90] = bytes((x, y))
        entry, done = 'CutAndCache', 'CutDone'
    stack = cpu.sp
    cycles = f['run'](cpu, labels[entry], labels[done])
    assert cpu.sp == stack
    if union:
        assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, paths)
        assert list(cpu.memory[0x84:0x86]) == list(map(len, paths))
        assert list(cpu.memory[0x82:0x84]) == [grid.index[p[-1]] if p else 255 for p in paths]
    else:
        k['validate'](cpu, paths)
    if not grow:
        assert cpu.memory[0x80] == owner
    boxes = [f['strip'](*actors[0], d) for d in range(4)]
    boxes += [f['strip'](*a, d) for a, d in zip(actors[1:], dirs)]
    cells = [grid.rects[p] for path in paths for p in path]
    hits = [any(grid.overlap(b, c) for c in cells) for b in boxes]
    expected = (sum(hit << d for d, hit in enumerate(hits[:4])), hits[4], hits[5])
    assert tuple(cpu.memory[0x8A:0x8D]) == expected
    return cycles


def case(paths, owner, depth):
    current = [p[:] for p in paths]
    cpu = machine(current)
    removed = current[owner][depth:]
    del current[owner][depth:]
    cut = transaction(cpu, current, False, removed[0], owner, depth)
    replay = []
    for cell in removed:
        if not current[owner]:
            direction = 2 if owner == 0 else 3
        else:
            x, y = current[owner][-1]
            direction = f['baseline'].t2d.D.index((cell[0]-x, cell[1]-y))
        assert grid.grow(current, owner, direction)
        assert current[owner][-1] == cell
        replay.append(transaction(cpu, current, True, cell, owner, len(current[owner])-1))
    assert current == paths
    return dict(owner=owner, depth=depth, cut=cut, regrowth_count=len(replay),
                regrowth_max=max(replay), same_call_pair=cut+replay[0])


def stress():
    records = []
    for seed in range(16):
        rng = random.Random(seed)
        paths = [[], []]
        cpu = machine(paths)
        for _ in range(500):
            owner = rng.randrange(2)
            options = list(range(4))
            rng.shuffle(options)
            if any(grid.grow(paths, owner, d) for d in options):
                depth = len(paths[owner])-1
                value = transaction(cpu, paths, True, paths[owner][-1], owner, depth)
                records.append(('grow', value))
            elif paths[owner]:
                depth = rng.randrange(len(paths[owner]))
                target = paths[owner][depth]
                del paths[owner][depth:]
                value = transaction(cpu, paths, False, target, owner, depth)
                records.append(('cut', value))
    result = {}
    for kind in ('grow', 'cut'):
        values = [cycles for label, cycles in records if label == kind]
        result[kind] = dict(cases=len(values), max_cycles=max(values),
                            within=sum(x <= 1984 for x in values))
    return result


def pixel_oracle():
    cpu = machine([[], []])
    expected = {}
    for cell, (left, top, right, bottom) in grid.rects.items():
        if cell in grid.index:
            for y in range(top, bottom):
                for x in range(left, right):
                    expected[x, y] = grid.index[cell]
    for y in range(256):
        for x in range(256):
            cpu.memory[0x8E:0x90] = bytes((x, y))
            f['run'](cpu, labels['CutAndCache'], labels['CutDispatch'])
            assert cpu.memory[0x81] == expected.get((x, y), 255)
    return 65536

def main():
    t2d = f['baseline'].t2d
    long = max((t2d.long_grow(grid, seed, 500) for seed in range(1, 33)),
               key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650) for seed in range(33, 97)),
                 key=lambda item: max(map(len, item[1])))[1]
    witnesses = json.loads(Path(__file__).with_name('search-results.json').read_text())['witnesses']
    strongest = max(witnesses, key=lambda w: max(w['lengths']))
    two_rank = max((w for w in witnesses if all(w['lengths'])), key=lambda w: max(w['lengths']))
    balanced = max(witnesses, key=lambda w: min(w['lengths']))
    additional = [
        [[tuple(cell) for cell in path] for path in witness['paths']]
        for witness in (strongest, two_rank, balanced)
    ]
    fixtures = []
    for paths in (long, longer, *additional):
        rows = [case(paths, owner, depth) for owner, path in enumerate(paths)
                for depth in range(len(path))]
        double_root = []
        if all(paths):
            for first in (0, 1):
                cpu = machine(paths)
                current = [p[:] for p in paths]
                cycles = []
                for owner in (first, 1-first):
                    target = current[owner][0]
                    current[owner].clear()
                    cycles.append(transaction(cpu, current, False, target, owner, 0))
                double_root.append(dict(first=first, calls=cycles))
        fixtures.append(dict(lengths=list(map(len, paths)), rows=rows, double_root=double_root))
    print(json.dumps(dict(wrapper_bytes=len(code), fixtures=fixtures, stress=stress(), pixel_cases=pixel_oracle()), indent=2))


if __name__ == '__main__':
    main()
