#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build evidence
python3 src/generate.py
cd src
"${DASM:-dasm}" main.asm -f3 -o../build/TheCabin_Steg3B_NTSC.bin -l../build/TheCabin_Steg3B_NTSC.lst -s../build/TheCabin_Steg3B_NTSC.sym
