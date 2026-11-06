#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 src/generate.py
cd src
"${DASM:-dasm}" main.asm -f3 -o../build/TheCabin_Steg3A_NTSC.bin -l../build/TheCabin_Steg3A_NTSC.lst -s../build/TheCabin_Steg3A_NTSC.sym
