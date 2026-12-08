#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
DASM=${DASM:-dasm}
for v in a c; do
  n=0; [[ $v == c ]] && n=1
  "$DASM" dynamic.asm -f3 -DCONTINUOUS=$n -DEXHAUSTIVE=1 -o"$v.bin" -l"$v.lst" -s"$v.sym"
  test "$(wc -c < "$v.bin")" = 4096
  cat "$v.bin" "$v.bin" "$v.bin" "$v.bin" > "$v-F6.bin"
done
