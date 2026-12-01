#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 generate.py
mkdir -p build
for bank in 0 1 2 3; do
  dasm prototype.asm -DBANK=$bank -f3 -obuild/bank$bank.bin -lbuild/bank$bank.lst -sbuild/bank$bank.sym
  test "$(wc -c < build/bank$bank.bin)" -eq 4096
done
cat build/bank0.bin build/bank1.bin build/bank2.bin build/bank3.bin > build/TheCabin_Precomputed_NTSC_F6.bin
