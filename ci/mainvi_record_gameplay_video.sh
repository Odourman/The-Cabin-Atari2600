#!/usr/bin/env bash
set -euo pipefail
# Captures the actual unmodified Atari 2600 ROM in normal Stella with real X11 keyboard inputs.
# Presentation only: not a verification test, no fake frames or RAM injections.
ROOT="$GITHUB_WORKSPACE"
ROM="$ROOT/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$ROOT/ci/mainvi-gameplay-video"
mkdir -p "$OUT"
EXPECTED="cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d"
ACTUAL="$(sha256sum "$ROM" | awk '{print $1}')"
test "$ACTUAL" = "$EXPECTED"
echo "$ACTUAL  TheCabin_NTSC_F6.bin" > "$OUT/rom-sha256.txt"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
stella -fullscreen 1 -vsync 0 -video software -autopause 0 -bs F6 -audio.enabled 0 "$ROM" >"$OUT/stella-stdout.log" 2>"$OUT/stella-stderr.log" &
PID=$!
recpid=""
inputpid=""
cleanup() {
  test -z "$inputpid" || kill "$inputpid" 2>/dev/null || true
  test -z "$recpid" || kill "$recpid" 2>/dev/null || true
  kill "$PID" 2>/dev/null || true
  wait "$PID" 2>/dev/null || true
}
trap cleanup EXIT
WIN=""
for n in $(seq 1 45); do
  if ! kill -0 "$PID" 2>/dev/null; then echo "Stella died"; cat "$OUT/stella-stderr.log"; exit 1; fi
  WIN="$(xdotool search --onlyvisible --pid "$PID" 2>/dev/null | tail -1 || true)"
  if [ -n "$WIN" ]; then break; fi
  sleep .2
done
test -n "$WIN" || { echo "No Stella window"; cat "$OUT/stella-stderr.log"; exit 1; }
xdotool windowactivate --sync "$WIN" >/dev/null 2>&1 || true
sleep 1
press_for() {
  local key="$1" secs="$2"
  xdotool keydown "$key"
  sleep "$secs"
  xdotool keyup "$key"
}
gameplay() {
  sleep 3
  press_for Right .9
  sleep .6
  press_for Down .7
  sleep .3
  press_for space .15
  sleep 2.8
  press_for Left 1.0
  sleep .3
  press_for Up .6
  press_for space .2
  sleep 2.3
  press_for Down 1.1
  press_for Right .6
  sleep 1.6
  press_for space .15
  sleep 3.5
  press_for Up .8
  sleep .15
  press_for space .2
  sleep 3.4
  press_for Right .7
  sleep 1.7
  press_for Left 1.1
  sleep 3.7
  # Start a second fresh example in the same video.
  press_for F2 .18
  sleep 2
  press_for Down 1.1
  sleep 1.2
  press_for Right 1.3
  press_for space .2
  sleep 3.5
  press_for Left .9
  press_for Up .7
  press_for space .2
  sleep 2
  press_for Down 1.3
  sleep 1
  press_for space .2
  sleep 2
  # Remaining time: let the real vine timers and monsters run.
}
gameplay >"$OUT/keyboard-log.txt" 2>&1 &
inputpid=$!
# Capture physical window output from the virtual display; 60 seconds at 60 fps.
ffmpeg -y -hide_banner -loglevel warning \
  -f x11grab -draw_mouse 0 -framerate 60 -video_size 960x720 -i "$DISPLAY+0,0" \
  -t 60 -an -c:v libx264 -preset veryfast -crf 19 \
  -pix_fmt yuv420p -movflags +faststart \
  -metadata title="The Cabin – actual Stella 6.7.1 ROM gameplay, experimental F6 NTSC" \
  "$OUT/TheCabin_MAINVI_aktuell_ROM_gameplay_60sek.mp4"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT/TheCabin_MAINVI_aktuell_ROM_gameplay_60sek.mp4"
test "$(stat -c%s "$OUT/TheCabin_MAINVI_aktuell_ROM_gameplay_60sek.mp4")" -gt 50000
