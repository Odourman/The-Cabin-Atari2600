"""CPU proof of T2M decoding and direct suffix removal on supplied hit cells."""
import itertools
import json
from pathlib import Path
import runpy
import sys

t2e, t2f, t2g, t2h, t2i, t2m, binaries = map(lambda p: Path(p).resolve(), sys.argv[1:8])
sys.argv = [str(t2i / 'bench.py'), *map(str, (t2e, t2f, t2g, t2h, binaries)), 'k']
k = runpy.run_path(str(t2i / 'bench.py'))
sys.argv = [str(t2m / 'bench.py'), str(t2e)]
m = runpy.run_path(str(t2m / 'bench.py'))
f, grid = k['f'], k['grid']
code = (binaries / 'decode.bin').read_bytes()
symbols = {fields[0]: int(fields[1], 16)
           for line in (binaries / 'decode.sym').read_text().splitlines()
           if len(fields := line.split()) >= 2 and len(fields[1]) == 4
           and all(c in '0123456789abcdef' for c in fields[1])}


def pack(bits):
    return bytes(int(bits[i:i+8].ljust(8, '0'), 2) for i in range(0, len(bits), 8))


def machine(paths):
    cpu = k['machine'](paths)
    k['h']['g']['install_tables'](cpu.memory)
    cpu.memory[symbols['Start']:symbols['End']] = code
    cpu.memory[0x90:0xA7] = f['bitmap'](grid, paths)
    payload = [pack(m['encode'](path, owner)) for owner, path in enumerate(paths)]
    joined = b''.join(payload)
    assert len(joined) <= 27
    cpu.memory[0xA7:0xA7+len(joined)] = joined
    for new, old in enumerate((2, 0, 3, 1)):
        for cell, (x, y) in enumerate(grid.eligible):
            dx, dy = f['baseline'].t2d.D[old]
            cpu.memory[0xF400+256*new+cell] = grid.index.get((x+dx, y+dy), 255)
    return cpu, [0, len(payload[0])]


def measure(paths, target):
    cpu, offsets = machine(paths)
    cpu.memory[0x81] = grid.index[target]
    cycles = 0
    actual_owner = None
    expected_owner = next((owner for owner, path in enumerate(paths) if target in path), None)
    for owner, path in enumerate(paths):
        if not path:
            continue
        cpu.memory[0x80] = owner
        cpu.memory[0x82] = len(path)-1
        cpu.memory[0x83] = 255
        cpu.memory[0x84] = 0
        cpu.memory[0xE3] = offsets[owner]
        sp = cpu.sp
        cycles += f['run'](cpu, symbols['Start'], symbols['Done'])
        assert cpu.sp == sp
        retained = path[:path.index(target)] if target in path else path
        assert cpu.memory[0x83] == (grid.index[retained[-1]] if retained else 255)
        assert cpu.memory[0x84] == len(retained)
        if cpu.memory[0x85]:
            actual_owner = owner
            break
    assert actual_owner == expected_owner
    expected = [path[:path.index(target)] if i == expected_owner else path
                for i, path in enumerate(paths)]
    assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, expected)
    left, top, _, _ = grid.rects[target]
    depth = paths[expected_owner].index(target) if expected_owner is not None else 0
    # T2K's dual-map cache becomes a union reader when its second map is zero.
    # Use the previously measured T2G union reader here to avoid including
    # that redundant OR and preserve the encoded stream in RAM.
    g = k['h']['g']
    cache_cycles, _ = f['cache'](cpu, g['cache_g'], grid, expected,
                                [(left-8, top), (left-8, top), (left, top+1)],
                                (depth % 4, (depth + 3) % 4))
    return cycles, cache_cycles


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
        rows = []
        for cell in itertools.chain.from_iterable(paths):
            decode, cache = measure(paths, cell)
            rows.append(dict(cell=list(cell), decode=decode, cache=cache, total=decode+cache))
        missing = next(p for p in grid.eligible if all(p not in path for path in paths))
        miss, _ = measure(paths, missing)
        results.append(dict(lengths=list(map(len, paths)), miss=miss, rows=rows))
    print(json.dumps(dict(code_bytes=len(code), results=results), indent=2))


if __name__ == '__main__':
    main()
