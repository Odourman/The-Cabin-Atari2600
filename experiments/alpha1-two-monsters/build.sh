#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build evidence
python3 src/generate.py
cd src
"${DASM:-dasm}" render.asm -f3 -o../build/bank1.bin -l../build/bank1.lst -s../build/bank1.sym
python3 - <<'PY'
from pathlib import Path
import re
s=Path('../build/bank1.sym').read_text()
names=('GirlIdle','GirlStepA','GirlStepB','MonsterData','AxeData')
Path('renderlabels.inc').write_text(''.join(n+' = $'+re.search(r'^'+n+r'\s+([0-9a-f]+)',s,re.M)[1]+'\n' for n in names))
PY
"${DASM:-dasm}" main.asm -f3 -o../build/bank0.bin -l../build/bank0.lst -s../build/bank0.sym
cat ../build/bank0.bin ../build/bank1.bin > ../build/TheCabin_ALPHA1_DOORS_NTSC_F8.bin
