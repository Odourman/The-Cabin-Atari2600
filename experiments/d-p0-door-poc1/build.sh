#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build evidence
python3 src/generate.py
cd src
"${DASM:-dasm}" main.asm -f3 -o../build/TheCabin_D_P0_DOOR_POC1_NTSC.bin -l../build/TheCabin_D_P0_DOOR_POC1_NTSC.lst -s../build/TheCabin_D_P0_DOOR_POC1_NTSC.sym
