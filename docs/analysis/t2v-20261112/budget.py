"""Read the original allocator and assembled ROM symbol files without imports."""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys

src = Path(sys.argv[1])
allocator = ast.parse((src / 'src/generate.py').read_text())
ram = next(ast.literal_eval(item.value) for item in allocator.body
           if isinstance(item, ast.Assign) and any(
               isinstance(target, ast.Name) and target.id == 'RAM' for target in item.targets))
removed = {'TipCol', 'TipRow', 'VineDir', 'VineRun', 'CutCell', 'VineMap'}
old = sum(size for _, size in ram)
retained = sum(size for name, size in ram if name not in removed)
stack = 128-old
assert (old, retained, stack) == (120, 80, 8)
cursor = 0x80
for name, size in ram:
    assert re.search(rf'^{name} = \${cursor:02X}$', (src/'src/ram.inc').read_text(), re.M)
    cursor += size
build = src/'build'
banks = []
for i in range(4):
    symbols = (build/f'bank{i}.sym').read_text()
    end = int(re.search(r'^CodeEnd\s+([a-f0-9]+)', symbols, re.M)[1], 16)
    banks.append(dict(bank=i, code_end=hex(end), contiguous_tail_before_stubs=0xFF80-end))
rom = (build/'TheCabin_NTSC_F6.bin').read_bytes()
assert rom == b''.join((build/f'bank{i}.bin').read_bytes() for i in range(4))
assert len(rom) == 16384
print(json.dumps(dict(rom_sha256=hashlib.sha256(rom).hexdigest(), original_ram=old,
                      stack=stack, retained_ram=retained, removed=sorted(removed),
                      dual_bitmap_minimum=retained+46+4+stack,
                      union_plus_owner_filter=retained+23+4+4+stack,
                      banks=banks), indent=2))
