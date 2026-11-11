#!/bin/sh
set -eu
output=${1:?Pass an output directory}
mkdir -p "$output"
source_dir=$(dirname "$0")
for routine in cut cache; do
    case "$routine" in
        cut) origin=f000 ;;
        cache) origin=fa00 ;;
    esac
    {
        printf '    processor 6502\n    org $%s\n' "$origin"
        sed 's/^    lsr a$/    lsr/' "$source_dir/$routine.asm"
    } > "$output/$routine.asm"
    "${DASM:-dasm}" "$output/$routine.asm" -f3 "-o$output/$routine.bin" "-l$output/$routine.lst"
done
