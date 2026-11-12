"""Compare T2G with the pinned T2F routines on the same CPU fixtures."""
import hashlib
import itertools
import json
from pathlib import Path
import runpy
import sys

t2e, t2f, binaries = map(lambda p: Path(p).resolve(), sys.argv[1:4])
sys.argv = [str(t2f / 'bench.py'), str(t2e)]
previous = runpy.run_path(str(t2f / 'bench.py'))
grid = previous['baseline'].t2d.Grid('hybrid4x8')
source = Path(__file__).with_name('cache.asm')
cache_g = (binaries / 'cache-g.bin').read_bytes()
cache_f = (binaries / 'cache.bin').read_bytes()
cut_code = (binaries / 'cut.bin').read_bytes()
assemble = previous['assemble']
assert cache_g == assemble(source.read_text(), previous['CACHE_ORIGIN'])
assert cache_f == assemble((t2f / 'cache.asm').read_text(), previous['CACHE_ORIGIN'])
assert cut_code == assemble((t2f / 'cut.asm').read_text(), previous['ORIGIN'])


def install_tables(memory):
    # Use the T2F dense row starts. Interior rows start at bit offset 2 or 6.
    starts = [memory[0xFC00 + row] for row in range(grid.nrows)
              if memory[0xFC10 + row]]
    assert {index % 8 for index in starts} == {2, 6}
    for y in range(grid.tops[0], grid.ends[-1]):
        last_pixel = min(y + 11, grid.ends[-1] - 1)
        memory[0xFD00 + y - grid.tops[0]] = memory[0xF900 + last_pixel]
    for index in range(len(grid.eligible)):
        memory[0xFE00 + index] = 128 >> (index % 8)
    for alignment, addresses in ((2, (0xFC40, 0xFC98, 0xFD98)),
                                 (6, (0xFEB8, 0xFF10, 0xF340))):
        for index, x in enumerate(range(33, 120)):
            first = max(x, 40)
            last = min(x + 7, 119)
            start_cell = alignment + (first - 40) // 4
            end_cell = alignment + (last - 40) // 4
            byte = start_cell // 8
            masks = [0, 0]
            for cell in range(start_cell, end_cell + 1):
                masks[cell // 8 - byte] |= 128 >> (cell % 8)
            for address, value in zip(addresses, (byte, *masks)):
                memory[address + index] = value


def machine(paths):
    cpu = previous['load'](grid, paths, cut_code)
    install_tables(cpu.memory)
    return cpu


def measure(cpu, paths, positions, directions):
    cache = previous['cache']
    old_cycles, old = cache(cpu, cache_f, grid, paths, positions, directions)
    new_cycles, new = cache(cpu, cache_g, grid, paths, positions, directions)
    assert old == new
    return old_cycles, new_cycles


def test_all_anchors(cpu, paths):
    old_max = new_max = 0
    for y in range(46, 135):
        for x in range(28, 125):
            old, new = measure(cpu, paths, [(x, y)] * 3, (x % 4, y % 4))
            old_max, new_max = max(old_max, old), max(new_max, new)
    return {'old_max': old_max, 'new_max': new_max, 'queries': 8633 * 6}


class TracedMemory(bytearray):
    """Record the bitmap masks actually read by Query on an empty board."""
    def __getitem__(self, address):
        if isinstance(address, int) and 0x90 <= address < 0xA7:
            index = address - 0x90
            mask = self.cpu.a
            assert mask and not self.masks[index] & mask
            self.masks[index] |= mask
            self.reads += 1
        return super().__getitem__(address)


def test_query_footprints():
    cpu = machine([[], []])
    memory = TracedMemory(cpu.memory)
    memory.cpu = cpu
    cpu.memory = memory
    origin = previous['CACHE_ORIGIN']
    memory[origin:origin+len(cache_g)] = cache_g
    # First JSR in the wrapper invokes Query. Direct calls start below
    # two synthetic return-address bytes and stop at the chosen sentinel.
    first_call = 14
    assert cache_g[first_call] == 0x20
    query = int.from_bytes(cache_g[first_call+1:first_call+3], 'little')
    sentinel = 0xE000
    memory[0x1FE:0x200] = (sentinel - 1).to_bytes(2, 'little')
    rectangles = [grid.rects[cell] for cell in grid.eligible]
    max_reads = [0, 0, 0, 0]
    count = 0
    for y in range(46, 146):
        for x in range(28, 125):
            for direction in range(4):
                cpu.x = direction
                cpu.sp = 0xFD
                memory[0xDD] = x
                memory[0xDE] = y
                memory.masks = bytearray(23)
                memory.reads = 0
                previous['run'](cpu, query, sentinel)
                assert cpu.a == 0 and cpu.sp == 0xFF
                expected = bytearray(23)
                rect = previous['strip'](x, y, direction)
                for index, cell_rect in enumerate(rectangles):
                    if grid.overlap(rect, cell_rect):
                        expected[index // 8] |= 128 >> (index % 8)
                assert memory.masks == expected, (x, y, direction)
                max_reads[direction] = max(max_reads[direction], memory.reads)
                count += 1
    assert max_reads == [3, 3, 2, 2]
    return {'exact_empty_board_masks_checked': count, 'max_reads_by_direction': max_reads}


def main():
    source_grid = previous['baseline'].t2d
    short = [
        [(13,r) for r in range(3)] + [(c,2) for c in range(12,8,-1)] + [(9,r) for r in range(3,11)],
        [(13,r) for r in range(12,9,-1)] + [(c,10) for c in range(14,18)] + [(17,r) for r in range(9,1,-1)],
    ]
    long = max((source_grid.long_grow(grid, seed, 500)
                for seed in range(1, 33)), key=lambda item: item[0])[1]
    longer = max((source_grid.long_grow(grid, seed, 650)
                  for seed in range(33, 97)), key=lambda item: max(map(len, item[1])))[1]
    rows = []
    for name, paths in [('T1', short), ('T2E', long), ('62 cells', longer)]:
        for owner, path in enumerate(paths):
            for depth, target in enumerate(path):
                current = [p[:] for p in paths]
                cpu = machine(current)
                left, top, _, _ = grid.rects[target]
                positions = [(left-8, top), (left-8, top), (left, top+1)]
                directions = (depth % 4, (depth + 3) % 4)
                cut = previous['cut'](cpu, grid, cut_code, current, owner, depth)
                old, new = measure(cpu, current, positions, directions)
                rows.append(dict(fixture=name, owner=owner, depth=depth, cut=cut,
                                 old_cache=old, new_cache=new, old_total=cut+old, new_total=cut+new))
    for paths, owner in itertools.product((short, long), (0, 1)):
        current = [p[:] for p in paths]
        cpu = machine(current)
        cut = sum(previous['cut'](cpu, grid, cut_code, current, who, 0)
                  for who in (owner, 1-owner))
        old, new = measure(cpu, current, [(72, 46), (72, 138), (80, 134)], (0, 3))
        rows.append(dict(fixture='two root cuts', owner=owner, lengths=list(map(len, paths)),
                         cut=cut, old_cache=old, new_cache=new, old_total=cut+old, new_total=cut+new))
    expected = json.loads((t2f / 'results.json').read_text())['rows']
    assert [r['old_total'] for r in rows] == [r['total'] for r in expected]
    print(json.dumps(dict(assembler='DASM 2.20.14.1', cpu='py65 1.2.0 NMOS 6502',
                          cache_code_bytes=len(cache_g), sha256=hashlib.sha256(cache_g).hexdigest(),
                          anchor_audit=test_all_anchors(machine(long), long),
                          footprint_audit=test_query_footprints(), rows=rows), indent=2))


if __name__ == '__main__':
    main()
