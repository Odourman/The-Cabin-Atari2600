#!/bin/bash
set -euo pipefail
rom=$(realpath "$1"); out=$(realpath -m "$2"); n=$3; R=${RESTORE_DIR:-$(cd "$(dirname "$0")/../restore" && pwd)}; mkdir -p "$out/home/.config"; export HOME="$out/home" XDG_CONFIG_HOME="$out/home/.config" LD_LIBRARY_PATH="$R/kit/lib" SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=x11 RR_START_DIR="$out" RR_LOADED_ROM="$out/loaded.bin" RR_SEED=${RR_SEED:-314159265} CABIN_RECORD_LIMIT="$n" RC1_REGISTERS=1 THECABIN_TIA_TRACE=1 H5_DONE="$out/complete.marker" CABIN_NATIVE_FRAMES="$out/native-frames.gz" CABIN_NATIVE_AUDIO="$out/native-audio.s16" CABIN_P1_MASK="$out/p1-mask.gz" QUAL_ROM="$rom" QUAL_DIR="$out" STELLA="$R/observer/stella-observer";
if [[ ${4:-} == bus ]]; then export H5_RECORD_GUARD_FAILURE=1 RR_SEED=987654321; fi
if [[ ${4:-} == fixture ]]; then export CABIN_FIXTURE_FILE="$(realpath "$5")"; fi
xvfb-run -a bash -c '
 set -euo pipefail
 mkfifo "$QUAL_DIR/trace.pipe"
 gzip -1 < "$QUAL_DIR/trace.pipe" > "$QUAL_DIR/tia.log.gz" & z=$!
 "$STELLA" -fullscreen 0 -vsync 0 -speed 8 -turbo 1 -video software -autopause 0 -plr.stats 0 -bs F6 -ld B -format NTSC -audio.enabled 1 "$QUAL_ROM" > "$QUAL_DIR/stella.stdout" 2> "$QUAL_DIR/trace.pipe" &
 p=$!; trap "kill $p 2>/dev/null || true; wait $p 2>/dev/null || true; wait $z 2>/dev/null || true; rm -f \"$QUAL_DIR/trace.pipe\"" EXIT
 for i in $(seq 1 2000); do test -s "$H5_DONE" && break; kill -0 "$p"; sleep .05; done
 test -s "$H5_DONE"
 kill "$p" 2>/dev/null || true; wait "$p" 2>/dev/null || true; wait "$z"; rm -f "$QUAL_DIR/trace.pipe"; trap - EXIT
'
cmp "$out/loaded.bin" "$rom"; gzip -t "$out/native-frames.gz" "$out/p1-mask.gz" "$out/tia.log.gz"
