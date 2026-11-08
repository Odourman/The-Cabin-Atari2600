#!/usr/bin/env bash
# Natural unmodified-ROM gameplay: no forced RIOT writes and no player inputs.
set -euo pipefail
ROOT="$GITHUB_WORKSPACE"
ROM="$ROOT/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$ROOT/ci/mainvi-monster-start"
mkdir -p "$OUT"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
THECABIN_TIA_TRACE=1 "$STELLA_INSTRUMENTED" \
  -fullscreen 1 -vsync 0 -video software -autopause 0 \
  -plr.stats 1 -bs F6 -audio.enabled 0 "$ROM" \
  >"$OUT/stella.stdout" 2>"$OUT/tia-and-monster-states.log" &
PID=$!
trap 'kill "$PID" 2>/dev/null || true; wait "$PID" 2>/dev/null || true' EXIT
WIN=""
for i in $(seq 1 60); do
  if ! kill -0 "$PID" 2>/dev/null; then echo "Stella exited prematurely"; cat "$OUT/stella.stdout"; exit 2;fi
  WIN="$(xdotool search --onlyvisible --pid "$PID" 2>/dev/null | tail -1 || true)"
  if [[ -n "$WIN" ]];then break;fi
  sleep .15
done
test -n "$WIN" || { echo "Could not find Stella window"; exit 3; }
xdotool windowactivate --sync "$WIN" >/dev/null 2>&1 || true
import -window "$WIN" -silent "$OUT/start-screen.png"
ffmpeg -hide_banner -loglevel warning -y -f x11grab -draw_mouse 0 \
 -framerate 30 -video_size 960x720 -i "$DISPLAY+0,0" \
 -t 15 -an -c:v libx264 -preset veryfast -crf 20 \
 -pix_fmt yuv420p -movflags +faststart \
 "$OUT/monster-start-real-Stella-15s.mp4"
import -window "$WIN" -silent "$OUT/end-screen.png"
echo "Logged $(grep -c '^THECABIN_TIA_FRAME,' "$OUT/tia-and-monster-states.log" || true) real TIA frames"
test -s "$OUT/monster-start-real-Stella-15s.mp4"
kill "$PID" 2>/dev/null || true
wait "$PID" 2>/dev/null || true
trap - EXIT
