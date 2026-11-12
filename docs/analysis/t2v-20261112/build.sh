#!/bin/sh
set -eu
out=${1:?Pass output directory}
mkdir -p "$out"
src=$(dirname "$0")
"${DASM:-dasm}" "$src/transaction.asm" -f3 -DUNION=0 "-o$out/transaction.bin" "-s$out/transaction.sym"
"${DASM:-dasm}" "$src/transaction.asm" -f3 -DUNION=1 "-o$out/transaction-union.bin" "-s$out/transaction-union.sym"
"${DASM:-dasm}" "$src/union.asm" -f3 "-o$out/union.bin" "-s$out/union.sym"
