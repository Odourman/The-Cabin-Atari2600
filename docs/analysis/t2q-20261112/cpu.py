"""Cycle counts for summary operations, including RTS."""
import json
from pathlib import Path
import sys

from py65.devices.mpu6502 import MPU

t2e, binaries = sys.argv[1:]
sys.argv = [sys.argv[0], t2e]
from bench import grid, layouts

directory = Path(binaries)
code = (directory / 'summary.bin').read_bytes()
symbols = {parts[0]: int(parts[1], 16)
           for line in (directory / 'summary.sym').read_text().splitlines()
           if len(parts := line.split()) >= 2 and len(parts[1]) == 4
           and all(c in '0123456789abcdef' for c in parts[1])}
cpu = MPU(memory=bytearray(65536))
cpu.memory[0x8000:0x8000+len(code)] = code
lookup = {}
growth = set()
sentinel = 0x8300


def run(label, cell):
    cpu.pc = symbols[label]
    cpu.y = cell
    cpu.sp = 0xFD
    cpu.memory[0x1FE:0x200] = (sentinel-1).to_bytes(2, 'little')
    before = cpu.processorCycles
    for _ in range(30):
        if cpu.pc == sentinel:
            return cpu.processorCycles-before
        cpu.step()
    raise AssertionError(label)


for cell, point in enumerate(grid.eligible):
    bucket = layouts['tile_3x5'](*point)
    byte, bit = divmod(bucket, 8)
    mask = 1 << bit
    cpu.memory[0x8100+cell] = byte
    cpu.memory[0x8200+cell] = mask
    for owner0, owner1, expected in ((0, 0, 255), (0, 1, 1), (1, 0, 0), (1, 1, 2)):
        cpu.memory[0xA7:0xAB] = bytes(4)
        cpu.memory[0xA7+byte] = mask * owner0
        cpu.memory[0xA9+byte] = mask * owner1
        cycles = run('Lookup', cell)
        assert cpu.a == expected
        lookup.setdefault(expected, set()).add(cycles)
    for owner, label in enumerate(('GrowZero', 'GrowOne')):
        cpu.memory[0xA7:0xAB] = bytes(4)
        growth.add(run(label, cell))
        assert cpu.memory[0xA7+2*owner+byte] == mask
        assert sum(cpu.memory[0xA7:0xAB]) == mask

print(json.dumps(dict(code_bytes=len(code), lookup_cases=4*len(grid.eligible),
                      growth_cases=2*len(grid.eligible),
                      lookup_cycles={k: sorted(v) for k, v in lookup.items()},
                      growth_cycles=sorted(growth)), indent=2))
