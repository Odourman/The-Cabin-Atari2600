#!/bin/sh
set -eu
previous=${1:?Pass the T2F directory}
output=${2:?Pass an output directory}
sh "$previous/build.sh" "$output"
source_dir=$(dirname "$0")
{
    printf '    processor 6502\n    org $fa00\n'
    sed 's/^    lsr a$/    lsr/' "$source_dir/cache.asm"
} > "$output/cache-g.asm"
"${DASM:-dasm}" "$output/cache-g.asm" -f3 "-o$output/cache-g.bin" "-l$output/cache-g.lst"
