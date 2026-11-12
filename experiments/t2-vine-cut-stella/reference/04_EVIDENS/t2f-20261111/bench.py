"""Isolated CPU experiment. Pass the directory containing the extracted T2E bundle."""
import hashlib
import json
from pathlib import Path
import re
import sys

from py65.assembler import Assembler
from py65.devices.mpu6502 import MPU

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import t2e_opcode_model as baseline

D = baseline.t2d.D
ORIGIN = 0xF000
CACHE_ORIGIN = 0xFA00
ABSENT = 255


def assemble(source, start):
    assembler = Assembler(MPU())
    labels = {}
    instructions = []
    pc = start
    for line in source.splitlines():
        line = line.split(';', 1)[0].strip()
        if not line:
            continue
        if line.endswith(':'):
            labels[line[:-1]] = pc
            continue
        match = re.fullmatch(r'(beq|bne|bmi|bcc|bcs|jmp|jsr) ([A-Za-z]+)', line)
        if match:
            line = f'{match[1]} @{match[2]}'
        probe = re.sub(r'@[A-Za-z]+', '$f000', line)
        instructions.append((pc, line))
        pc += len(assembler.assemble(probe, pc))
    output = bytearray()
    for pc, line in instructions:
        for name in re.findall(r'@([A-Za-z]+)', line):
            dest = labels[name]
            if line.startswith(('beq ', 'bne ', 'bmi ', 'bcc ', 'bcs ')):
                assert -128 <= dest - pc - 2 <= 127
            line = line.replace('@' + name, f'${dest:04x}')
        output.extend(assembler.assemble(line, pc))
    return bytes(output)


def run(cpu, start, end):
    cpu.pc = start
    previous_cycles = cpu.processorCycles
    for _ in range(40000):
        if cpu.pc == end:
            return cpu.processorCycles - previous_cycles
        cpu.step()
    raise RuntimeError(f'CPU failed to reach {end:04x}')


def bitmap(grid, paths):
    union = baseline.t2d.OneBitmap(grid)
    union.encode(paths)
    return union.bits


def pack(grid, paths):
    slots = bytearray(46)
    assert sum(map(len, paths)) <= 184
    for owner, path in enumerate(paths):
        for depth, (current, prior) in enumerate(zip(path[1:], path), 1):
            dx, dy = prior[0] - current[0], prior[1] - current[1]
            slot = depth if owner == 0 else 183 - depth
            slots[slot // 4] |= D.index((dx, dy)) << (2 * (slot % 4))
    return slots


def load(grid, paths, code):
    memory = bytearray(65536)
    memory[ORIGIN:ORIGIN + len(code)] = code
    for index, (x, y) in enumerate(grid.eligible):
        memory[0xF100 + index] = index // 8
        memory[0xF200 + index] = 255 ^ (128 >> (index % 8))
        for direction, (dx, dy) in enumerate(D):
            memory[0xF400 + direction * 256 + index] = grid.index.get((x + dx, y + dy), ABSENT)
    memory[0xF800:0xFA00] = bytes([255]) * 512
    for x in range(40, 120):
        memory[0xF800 + x] = (x - 40) // 4
    for row, (top, bottom) in enumerate(zip(grid.tops, grid.ends)):
        memory[0xF900 + top:0xF900 + bottom] = bytes([row]) * (bottom - top)
        indices = [index for index, cell in enumerate(grid.eligible) if cell[1] == row]
        assert len(indices) in (1, 20)
        memory[0xFC00 + row] = min(indices)
        memory[0xFC10 + row] = int(len(indices) == 20)
    memory[0xFC20:0xFC30] = bytes((1, 2, 4, 8, 8, 255, 0, 0, 0, 0, 12, 255, 0, 3, 4, 4))
    memory[0x82:0x84] = bytes(grid.index[path[-1]] if path else ABSENT for path in paths)
    memory[0x84:0x86] = bytes(map(len, paths))
    memory[0x90:0xA7] = bitmap(grid, paths)
    memory[0xA7:0xD5] = pack(grid, paths)
    return MPU(memory=memory)


def cut(cpu, grid, code, paths, owner, depth):
    cell = paths[owner][depth]
    cpu.memory[0x80] = owner
    cpu.memory[0x81] = grid.index[cell]
    elapsed = run(cpu, ORIGIN, ORIGIN + len(code))
    paths[owner] = paths[owner][:depth]
    assert cpu.memory[0x90:0xA7] == bitmap(grid, paths)
    assert cpu.memory[0x84:0x86] == bytes(map(len, paths))
    assert cpu.memory[0x82:0x84] == bytes(grid.index[p[-1]] if p else ABSENT for p in paths)
    return elapsed


def strip(x, y, direction):
    return ((x+8, y, x+9, y+12), (x-1, y, x, y+12),
            (x, y+12, x+8, y+13), (x, y-1, x+8, y))[direction]


def cache(cpu, code, grid, paths, actor_positions, monster_dirs):
    memory = cpu.memory
    memory[CACHE_ORIGIN:CACHE_ORIGIN + len(code)] = code
    memory[0xD5:0xD8] = bytes(x for x, _ in actor_positions)
    memory[0xD8:0xDB] = bytes(y for _, y in actor_positions)
    memory[0xDB:0xDD] = bytes(monster_dirs)
    stack_before = cpu.sp
    elapsed = run(cpu, CACHE_ORIGIN, CACHE_ORIGIN + len(code))
    assert cpu.sp == stack_before
    rects = [strip(*actor_positions[0], d) for d in range(4)]
    rects += [strip(*position, direction)
              for position, direction in zip(actor_positions[1:], monster_dirs)]
    cells = [grid.rects[cell] for path in paths for cell in path]
    hits = [any(grid.overlap(rect, cell) for cell in cells) for rect in rects]
    expected = (sum(hit << d for d, hit in enumerate(hits[:4])), hits[4], hits[5])
    assert tuple(cpu.memory[0x8A:0x8D]) == expected, (actor_positions, monster_dirs, tuple(cpu.memory[0x8A:0x8D]), expected)
    return elapsed, expected


def main():
    grid = baseline.t2d.Grid('hybrid4x8')
    source = Path(__file__).with_name('cut.asm').read_text()
    code = assemble(source, ORIGIN)
    cache_code = assemble(Path(__file__).with_name('cache.asm').read_text(), CACHE_ORIGIN)
    if len(sys.argv) > 2:
        assembled = Path(sys.argv[2])
        dasm_cut = (assembled / 'cut.bin').read_bytes()
        dasm_cache = (assembled / 'cache.bin').read_bytes()
        assert (code, cache_code) == (dasm_cut, dasm_cache)
        code, cache_code = dasm_cut, dasm_cache
    old_code, _ = baseline.codegen()
    fixture = [
        [(13,r) for r in range(3)] + [(c,2) for c in range(12,8,-1)] + [(9,r) for r in range(3,11)],
        [(13,r) for r in range(12,9,-1)] + [(c,10) for c in range(14,18)] + [(17,r) for r in range(9,1,-1)],
    ]
    long = max((baseline.t2d.long_grow(grid, seed, 500)
                for seed in range(1, 33)), key=lambda item: item[0])[1]
    longer = max((baseline.t2d.long_grow(grid, seed, 650)
                  for seed in range(33, 97)), key=lambda item: max(map(len, item[1])))[1]
    rows = []
    for name, paths in [('T1', fixture), ('T2E', long), ('longer search', longer)]:
        for owner, path in enumerate(paths):
            for depth, target in enumerate(path):
                current = [p[:] for p in paths]
                cpu = load(grid, current, code)
                # Force a collision probe at the struck cell to catch stale cache.
                left, top, _, _ = grid.rects[target]
                positions = [(left-8, top), (left-8, top), (left, top+1)]
                monster_dirs = (depth % 4, (depth + 3) % 4)
                _, before = cache(cpu, cache_code, grid, paths, positions, monster_dirs)
                elapsed = cut(cpu, grid, code, current, owner, depth)
                cache_cycles, after = cache(cpu, cache_code, grid, current, positions, monster_dirs)
                assert before[0] & 1
                old_mem, _ = baseline.load_machine(grid, paths, target, owner, old_code)
                old_cpu = MPU(memory=old_mem)
                old_cycles = run(old_cpu, ORIGIN, ORIGIN + len(old_code) - 1)
                old_cpu.step()  # Include BRK to compare with the original T2E report.
                assert old_cpu.processorCycles == old_cycles + 7
                assert old_cpu.memory[0x90:0xA7] == bitmap(grid, current)
                rows.append(dict(fixture=name, lengths=list(map(len, paths)), owner=owner,
                                 depth=depth, removed=len(path)-depth, cut=elapsed,
                                 cache=cache_cycles, total=elapsed+cache_cycles,
                                 stale_cache_exposed=before != after, t2e=old_cycles+7))
    for paths in (fixture, long, longer):
        if not all(paths):
            continue
        for first in (0, 1):
            current = [p[:] for p in paths]
            cpu = load(grid, current, code)
            cycle_counts = [cut(cpu, grid, code, current, owner, 0) for owner in (first, 1-first)]
            cache_cycles, expected = cache(cpu, cache_code, grid, current,
                                           [(72, 46), (72, 138), (80, 134)], (0, 3))
            assert expected == (0, 0, 0)
            rows.append(dict(fixture='two root cuts', lengths=list(map(len, paths)), owner=first,
                             cuts=cycle_counts, cache=cache_cycles, total=sum(cycle_counts)+cache_cycles))
    # Check that RAM-coordinate probes cover the small (4 pixel) hybrid row,
    # entry cells, edges and the complete room, using an independent AABB oracle.
    oracle_checks = 0
    cpu = load(grid, long, code)
    for y in range(46, 135):
        for x in range(28, 125):
            cache(cpu, cache_code, grid, long, [(x, y)] * 3, (x % 4, y % 4))
            oracle_checks += 6
    print(json.dumps(dict(cache_code_bytes=len(cache_code),
                          cache_code_sha256=hashlib.sha256(cache_code).hexdigest(),
                          coordinate_oracle_checks=oracle_checks, cpu='py65 1.2.0 NMOS 6502', code_bytes=len(code),
                          code_sha256=hashlib.sha256(code).hexdigest(),
                          rows=rows), indent=2))


if __name__ == '__main__':
    main()
