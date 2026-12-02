#!/usr/bin/env bash
set -euo pipefail
OUT="${CABIN_OUT:-$PWD/stella-evidence}";mkdir -p "$OUT"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy THECABIN_TIA_TRACE=1
export CABIN_NATIVE_FRAMES="$OUT/native-frames.gz" CABIN_NATIVE_AUDIO="$OUT/native-audio.s16"
unset THECABIN_REALTIME
export CABIN_SECONDS=${CABIN_SECONDS:-550}
"$STELLA" -fullscreen 0 -vsync 0 -speed "${CABIN_HOST_SPEED:-1.0}" -turbo 0 -video software -autopause 0 -plr.stats 0 -bs F6 -ld B -audio.enabled 1 "$PWD/fullgame/build/TheCabin_NTSC_F6.bin" > "$OUT/stella.stdout" 2> "$OUT/tia.log" &
SPID=$!
trap 'kill "$SPID" 2>/dev/null || true' EXIT
WIN=""
for i in $(seq 1 100); do
  kill -0 "$SPID" || { tail -100 "$OUT/tia.log"; exit 2; }
  WIN=$(xdotool search --onlyvisible --pid "$SPID" 2>/dev/null | tail -1 || true)
  test -z "$WIN" || break
  sleep .15
done
test -n "$WIN"
xdotool windowfocus "$WIN" || true
python3 "${CABIN_AGENT:-fullgame/stella_agent.py}" "$OUT/tia.log" fullgame/build/bank3.sym "$WIN" "$OUT/input.csv"
# Flush enough complete records beyond requested endpoint.
sleep 2
import -window "$WIN" "$OUT/end.png" || true
kill "$SPID" || true
wait "$SPID" || true
python3 fullgame/stella_summary.py "$OUT/tia.log" fullgame/build/bank3.sym "$OUT/summary.json"
python3 development/render-repair/encode_native.py "$OUT" "$STELLA_SRC/src/common/PaletteHandler.cxx" "$CABIN_FRAME_COUNT"
