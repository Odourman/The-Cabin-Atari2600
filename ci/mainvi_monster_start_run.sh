#!/usr/bin/env bash
# Native real-Stella playthrough with joystick movements only; NO RAM injection.
set -euo pipefail
ROOT="$GITHUB_WORKSPACE"
ROM="$ROOT/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$ROOT/ci/mainvi-monster-start"
mkdir -p "$OUT"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
THECABIN_PACE_MONSTER_TEST=1 THECABIN_TIA_TRACE=1 "$STELLA_INSTRUMENTED" \
  -fullscreen 1 -vsync 0 -speed 100 -turbo 0 -video software -autopause 0 \
  -plr.stats 1 -bs F6 -audio.enabled 0 "$ROM" \
  >"$OUT/stella.stdout" 2>"$OUT/tia-and-monster-states.log" &
PID=$!
AUTOPID=""
cleanup() {
  test -z "$AUTOPID" || { kill -TERM "$AUTOPID" 2>/dev/null || true; sleep .1; kill -KILL "$AUTOPID" 2>/dev/null || true; }
  kill -KILL "$PID" 2>/dev/null || true
  wait "$PID" 2>/dev/null || true
}
trap cleanup EXIT
WIN=""
for i in $(seq 1 60); do
  if ! kill -0 "$PID" 2>/dev/null; then echo "Stella exited before game"; exit 2;fi
  WIN="$(xdotool search --onlyvisible --pid "$PID" 2>/dev/null | tail -1 || true)"
  if [[ -n "$WIN" ]];then break;fi
  sleep .10
done
test -n "$WIN" || { echo "Could not find Stella window"; exit 3; }
xdotool windowactivate "$WIN" >/dev/null 2>&1 || true
python3 ci/mainvi_monster_start_joystick.py "$OUT/tia-and-monster-states.log" "$WIN" "$OUT/actual_joystick_events.csv" \
 > "$OUT/joystick-controller.log" 2>&1 &
AUTOPID=$!
# 15 seconds of truly rendered Stella frames. No synthetic images.
ffmpeg -hide_banner -loglevel warning -y -f x11grab -draw_mouse 0 \
 -framerate 30 -video_size 960x720 -i "$DISPLAY+0,0" \
 -t 15 -an -c:v libx264 -preset veryfast -crf 20 \
 -pix_fmt yuv420p -movflags +faststart \
 "$OUT/monster-start-real-Stella-15s.mp4"
test -s "$OUT/monster-start-real-Stella-15s.mp4"
# Do not access a stale window ID after recording. A missing end screenshot is not gameplay FAIL.
kill -TERM "$AUTOPID" 2>/dev/null || true
wait "$AUTOPID" 2>/dev/null || true
AUTOPID=""
echo "Captured $(grep -c '^THECABIN_TIA_FRAME,' "$OUT/tia-and-monster-states.log" || true) real TIA frames"
# Use SIGKILL to avoid waiting indefinitely for SDL cleanup in headless Xvfb.
kill -KILL "$PID" 2>/dev/null || true
wait "$PID" 2>/dev/null || true
trap - EXIT
