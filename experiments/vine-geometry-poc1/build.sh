#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
dasm src/vine_visual_poc1.asm -f3 -obuild/TheCabin_VINE_GEOMETRY_POC1_NTSC_4K.bin -lbuild/poc1.lst -sbuild/poc1.sym
[ "$(wc -c < build/TheCabin_VINE_GEOMETRY_POC1_NTSC_4K.bin)" -eq 4096 ]
sha256sum build/TheCabin_VINE_GEOMETRY_POC1_NTSC_4K.bin | tee build/SHA256.txt
