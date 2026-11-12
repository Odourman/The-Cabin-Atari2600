#!/bin/sh
set -eu
output=${1:?Pass the binary output directory}
mkdir -p "$output"
source_dir=$(dirname "$0")
"${DASM:-dasm}" "$source_dir/cut.asm" -f3 "-o$output/cut-k.bin" "-s$output/cut-k.sym"
{
    printf '    processor 6502\n    org $fa00\n'
    sed 's/^    lsr a$/    lsr/' "$source_dir/cache.asm"
} > "$output/cache-k.asm"
"${DASM:-dasm}" "$output/cache-k.asm" -f3 "-o$output/cache-k.bin"
