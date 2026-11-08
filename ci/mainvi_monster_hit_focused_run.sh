#!/usr/bin/env bash
# Short, bounded, unedited native-Stella video of a SINGLE genuine monster hit.
# No forced RAM, no artificial collision, no 6502 game-source modifications.
set -euo pipefail
ROOT="$GITHUB_WORKSPACE"
ROM="$ROOT/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$ROOT/ci/mainvi-monster-hit-evidence"
mkdir -p "$OUT"
EXPECTED=23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5
ACTUAL="$(sha256sum "$ROM" | cut -d' ' -f1)"
test "$EXPECTED" = "$ACTUAL"
echo "$ACTUAL  $(basename "$ROM")" >"$OUT/ROM_SHA256.txt"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
THECABIN_PACE_MONSTER_TEST=1 THECABIN_TIA_TRACE=1 "$STELLA_INSTRUMENTED" \
  -fullscreen 1 -vsync 0 -speed 100 -turbo 0 \
  -video software -autopause 0 -plr.stats 1 -bs F6 -audio.enabled 0 "$ROM" \
  >"$OUT/stella-stdout.log" 2>"$OUT/native-tia-riot-frames.log" &
STELLA_PID=$!
VIDEO_PID=""
cleanup() {
  xdotool keyup Left Right Up Down space F2 >/dev/null 2>&1 || true
  if [[ -n "$VIDEO_PID" ]];then
    kill -INT "$VIDEO_PID" 2>/dev/null || true
    wait "$VIDEO_PID" 2>/dev/null || true
  fi
  kill -KILL "$STELLA_PID" 2>/dev/null || true
  wait "$STELLA_PID" 2>/dev/null || true
}
trap cleanup EXIT
WIN=""
for i in $(seq 1 70);do
 if ! kill -0 "$STELLA_PID" 2>/dev/null; then
   echo "Stella exited before recording";tail -30 "$OUT/native-tia-riot-frames.log";exit 2
 fi
 WIN="$(xdotool search --onlyvisible --pid "$STELLA_PID" 2>/dev/null | tail -1 || true)"
 if [[ -n "$WIN" ]];then break;fi
 sleep .1
done
test -n "$WIN" || { echo "No visible Stella window";exit 3; }
timeout 5 xdotool windowactivate --sync "$WIN" >/dev/null 2>&1 || true
xdotool getwindowfocus >"$OUT/activated-window-id.txt" || true
printf 'Stella window=%s focus=%s\n' "$WIN" "$(cat "$OUT/activated-window-id.txt")" | tee "$OUT/window-focus-check.txt"
# Continuous footage from before the controller starts, including failed attempts.
ffmpeg -y -hide_banner -loglevel warning -nostdin \
 -f x11grab -draw_mouse 0 -framerate 30 -video_size 960x720 -i "$DISPLAY+0,0" \
 -t 55 -an -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \
 -movflags +faststart "$OUT/TheCabin_MAINVI_REAL_one_monster_hit_attempt.mp4" \
  >"$OUT/ffmpeg-stdout.log" 2>"$OUT/ffmpeg-stderr.log" &
VIDEO_PID=$!
sleep .15
set +e
python3 ci/mainvi_monster_hit_focused_bot.py \
 "$OUT/native-tia-riot-frames.log" "$OUT" 42 \
 >"$OUT/controller-stdout.log" 2>"$OUT/controller-stderr.log"
BOT_RC=$?
set -e
echo "$BOT_RC" >"$OUT/controller-exit-code.txt"
kill -INT "$VIDEO_PID" 2>/dev/null || true
wait "$VIDEO_PID" 2>/dev/null || true
VIDEO_PID=""
test -s "$OUT/TheCabin_MAINVI_REAL_one_monster_hit_attempt.mp4"
ffprobe -v error -show_entries format=duration,size \
 -of default=nw=1 "$OUT/TheCabin_MAINVI_REAL_one_monster_hit_attempt.mp4" | tee "$OUT/video-info.txt"
kill -KILL "$STELLA_PID" 2>/dev/null || true
wait "$STELLA_PID" 2>/dev/null || true
trap - EXIT
echo "Real Stella frames $(grep -c '^THECABIN_TIA_FRAME,' "$OUT/native-tia-riot-frames.log" || true)"
echo "Controller return code: $BOT_RC (independent analyzer decides PASS/FAIL)"
