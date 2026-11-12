"""Execute a prepared byte-mask commit and audit checkpoint storage."""
import json
from pathlib import Path
import runpy
import sys

t2e, t2f, t2g, t2h, t2i, t2k, binaries = map(lambda p: Path(p).resolve(), sys.argv[1:8])
sys.argv = [str(t2i / 'bench.py'), *map(str, (t2e, t2f, t2g, t2h, binaries)), 'k']
k = runpy.run_path(str(t2i / 'bench.py'))
f, grid = k['f'], k['grid']
ENTRY = 0x8000
MASK_LIMIT = 23


def commit(cpu, owner, old_map, new_map, path):
    """Use known deltas. This emitter models a prepared CPU commit only."""
    address = 0x90 + MASK_LIMIT * owner
    statements = ['lda #$00']
    changed = [(i, before, after) for i, (before, after) in enumerate(zip(old_map, new_map))
               if before != after]
    assert all(before & after == after for _, before, after in changed)
    for i, _, after in changed:
        if not after:
            statements.append(f'sta ${address+i:02x}')
    for i, _, after in changed:
        if after:
            statements.extend((f'lda ${address+i:02x}', f'and #${after:02x}',
                               f'sta ${address+i:02x}'))
    tip = grid.index[path[-1]] if path else 255
    statements.extend((f'lda #${owner:02x}', 'sta $80', f'lda #${tip:02x}',
                       f'sta ${0x82+owner:02x}', f'lda #${len(path):02x}',
                       f'sta ${0x84+owner:02x}'))
    code = f['assemble']('\n'.join(statements), ENTRY)
    cpu.memory[ENTRY:ENTRY+len(code)] = code
    return f['run'](cpu, ENTRY, ENTRY+len(code)), len(changed)


def index_audit(path, block_size):
    blocks = [path[start:start+block_size] for start in range(0, len(path), block_size)]
    block_bytes = [{grid.index[cell] // 8 for cell in block} for block in blocks]
    # A boundary stores the next block's first cell. The root is implicit.
    # Masks are sparse (one byte number + one mask byte per touched byte).
    return dict(checkpoints=max(0, len(blocks)-1),
                sparse_mask_bytes=2*sum(map(len, block_bytes)),
                max_bytes_per_block=max(map(len, block_bytes), default=0))


def main():
    t2d = f['baseline'].t2d
    short = [
        [(13,r) for r in range(3)] + [(c,2) for c in range(12,8,-1)] + [(9,r) for r in range(3,11)],
        [(13,r) for r in range(12,9,-1)] + [(c,10) for c in range(14,18)] + [(17,r) for r in range(9,1,-1)],
    ]
    long = max((t2d.long_grow(grid, seed, 500) for seed in range(1, 33)), key=lambda item: item[0])[1]
    longer = max((t2d.long_grow(grid, seed, 650) for seed in range(33, 97)),
                 key=lambda item: max(map(len, item[1])))[1]
    fixtures = {tuple(map(len, paths)): paths for paths in (short, long, longer)}
    previous = json.loads((t2k / 'results.json').read_text())
    rows = []
    for prior in previous['rows']:
        paths = fixtures[tuple(prior['lengths'])]
        owner, depth = prior['owner'], prior['depth']
        cell = paths[owner][depth]
        remaining = [path[:depth] if i == owner else path for i, path in enumerate(paths)]
        cpu = k['machine'](paths)
        before = f['bitmap'](grid, [paths[owner]])
        after = f['bitmap'](grid, [remaining[owner]])
        cycles, count = commit(cpu, owner, before, after, remaining[owner])
        k['validate'](cpu, remaining)
        left, top, _, _ = grid.rects[cell]
        cache, _ = f['cache'](cpu, k['cache'], grid, remaining,
                              [(left-8, top), (left-8, top), (left, top+1)],
                              (depth % 4, (depth + 3) % 4))
        assert cache == prior['cache']
        rows.append(dict(lengths=prior['lengths'], owner=owner, depth=depth,
                         affected_bytes=count, commit=cycles, cache=cache, total=cycles+cache,
                         headroom=1984-cycles-cache))
    indices = [
        dict(lengths=list(lengths), variants=[
            dict(block_size=size, ranks=[index_audit(path, size) for path in paths])
            for size in (4, 8, 12, 16)
        ])
        for lengths, paths in fixtures.items()
    ]
    print(json.dumps(dict(rows=rows, index_audit=indices), indent=2))


if __name__ == '__main__':
    main()
