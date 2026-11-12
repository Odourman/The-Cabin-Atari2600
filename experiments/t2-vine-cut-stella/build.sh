#!/bin/sh
# 16 KB F6 build: bank0 logic, bank1/bank3 room kernel (monster / axe sprites), bank2 top+bottom kernel.
set -eu
cd "$(dirname "$0")"
mkdir -p build evidence
python3 src/generate.py
cd src
DASM="${DASM:-dasm}"
"$DASM" mid.asm -f3 -DAXEBANK=0 -o../build/bank1.bin -l../build/bank1.lst -s../build/bank1.sym
"$DASM" mid.asm -f3 -DAXEBANK=1 -o../build/bank3.bin -l../build/bank3.lst -s../build/bank3.sym
python3 - <<'PY'
from pathlib import Path
import re
def syms(n):return {m[1]:m[2] for m in re.finditer(r'^(\w+)\s+([0-9a-f]+)',Path(f'../build/{n}.sym').read_text(),re.M)}
b1,b3=syms('bank1'),syms('bank3')
assert all(b1[n]==b3[n] for n in ('GirlPages','MidKernel')),'bank1/bank3 layouts differ'
labels={'GirlPages':b1['GirlPages'],'MidKernel':b1['MidKernel'],'MonsterPair':b1['MonsterPair'],
        'AxePair1':b3['AxePair1'],'AxePair2':b3['AxePair2']}
Path('renderlabels.inc').write_text(''.join(f'{n} = ${a}\n' for n,a in labels.items()))
PY
"$DASM" edge.asm -f3 -o../build/bank2.bin -l../build/bank2.lst -s../build/bank2.sym
"$DASM" main.asm -f3 -o../build/bank0.bin -l../build/bank0.lst -s../build/bank0.sym
for b in 0 1 2 3; do test "$(wc -c < ../build/bank$b.bin)" -eq 4096; done
cat ../build/bank0.bin ../build/bank1.bin ../build/bank2.bin ../build/bank3.bin > ../build/TheCabin_NTSC_F6.bin

cp ../build/TheCabin_NTSC_F6.bin ../build/TheCabin_VineCut_Diagnostic_NTSC_F6.bin
