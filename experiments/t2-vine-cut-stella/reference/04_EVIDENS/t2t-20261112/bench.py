"""Test prepared sectors in 6502 and measure incremental mask storage."""
import json
from pathlib import Path
import runpy
import sys

t2s = Path(sys.argv[1])
sys.argv = [str(t2s / 'bench.py'), *sys.argv[2:]]
s = runpy.run_path(str(t2s / 'bench.py'))
k, f, grid, o = (s[name] for name in ('k', 'f', 'grid', 'o'))
code, labels = s['r']['image']('sector')
CAPACITY = grid.bytelen


def sector(cells, form):
    masks = f['bitmap'](grid, [cells])
    entries = [(i, mask) for i, mask in enumerate(masks) if mask]
    assert entries
    sparse = bytes([len(entries), *(b for pair in entries for b in pair)])
    presence = sum(1 << i for i, _ in entries).to_bytes(3, 'little')
    dense = b'\x80' + presence + bytes(mask for _, mask in entries)
    if form == 'sparse':
        return sparse
    return min((sparse, dense), key=len)


def groups(path, size, depth=0):
    """The first slice can be a partial block. The other blocks stay aligned."""
    if depth >= len(path):
        return []
    first_end = min(len(path), (depth//size+1)*size)
    return [path[depth:first_end], *(path[i:i+size] for i in range(first_end, len(path), size))]


def payload(path, size, form, depth=0):
    return b''.join(sector(block, form) for block in groups(path, size, depth)) + b'\x00'


def measure(paths, owner, depth, size, form, cache):
    cpu = k['machine'](paths)
    start = labels['Start']
    cpu.memory[start:start+len(code)] = code
    selected = paths[owner]
    other = paths[1-owner]
    cpu.memory[0x90:0xA7] = f['bitmap'](grid, [selected])
    untouched = f['bitmap'](grid, [other])
    cpu.memory[0xA7:0xBE] = untouched
    if form == 'merged':
        # Compare one premerged mask per affected byte. Its generation is outside timing.
        stream = sector(selected[depth:], 'sparse') + b'\x00'
    else:
        stream = payload(selected, size, form, depth)
    assert len(stream) < 256
    cpu.memory[0x8200:0x8200+len(stream)] = stream
    elapsed = f['run'](cpu, start, labels['Done'])
    assert cpu.memory[0x90:0xA7] == f['bitmap'](grid, [selected[:depth]])
    assert cpu.memory[0xA7:0xBE] == untouched
    left, top, _, _ = grid.rects[selected[depth]]
    actual_cache, _ = f['cache'](cpu, k['cache'], grid, [selected[:depth], other],
                                 [(left-8, top), (left-8, top), (left, top+1)],
                                 (depth % 4, (depth + 3) % 4))
    assert cache == actual_cache
    return elapsed + cache


def main():
    t2d = f['baseline'].t2d
    long = max((t2d.long_grow(grid, seed, 500) for seed in range(1, 33)),
               key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650) for seed in range(33, 97)),
                 key=lambda item: max(map(len, item[1])))[1]
    peak = json.loads((o['t2m'] / 'results.json').read_text())['results'][0]['peak']['paths']
    peak = [[tuple(cell) for cell in path] for path in peak]
    refs = json.loads((t2s / 'results.json').read_text())['results']
    results = []
    for paths, ref in zip((long, longer, peak), refs, strict=True):
        options = []
        for size in (8, 16, 24, 32):
            for form in ('sparse', 'min_bytes'):
                sizes = [len(payload(p, size, form)) for p in paths]
                counts = [sum(len(groups(p, size)) for p in paths)]
                cycles = [measure(paths, row['owner'], row['depth'], size, form, row['cache'])
                          for row in ref['rows']]
                options.append(dict(size=size, form=form, stored_bytes=sum(sizes),
                                    checkpoints=sum(max(0, len(groups(p, size))-1) for p in paths),
                                    blocks=counts[0], max_cycles=max(cycles),
                                    within=sum(c <= 1984 for c in cycles),
                                    min_headroom=1984-max(cycles)))
        merged = [measure(paths, row['owner'], row['depth'], 0, 'merged', row['cache'])
                  for row in ref['rows']]
        options.append(dict(form='merged', max_cycles=max(merged),
                            within=sum(c <= 1984 for c in merged)))
        results.append(dict(lengths=list(map(len, paths)), cases=len(ref['rows']), options=options))
    print(json.dumps(dict(code_bytes=len(code), results=results), indent=2))


if __name__ == '__main__':
    main()
