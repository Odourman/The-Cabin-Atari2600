#!/usr/bin/env bash
set -euo pipefail
ROOT="$PWD"
OUT="$ROOT/stella-evidence"
mkdir -p "$OUT"
export SDL_VIDEODRIVER=x11
export THECABIN_TIA_TRACE=1
unset THECABIN_REALTIME
export CABIN_SECONDS=${CABIN_SECONDS:-480}
AUDIO=0
if pulseaudio --start --exit-idle-time=-1 && pactl load-module module-null-sink sink_name=cabin > "$OUT/pulse-module.txt" && pactl set-default-sink cabin; then
  export SDL_AUDIODRIVER=pulse
  AUDIO=1
else
  export SDL_AUDIODRIVER=dummy
fi
echo "$AUDIO" > "$OUT/audio-requested.txt"
"$STELLA" -fullscreen 0 -vsync 0 -speed 1.0 -turbo 0 -video software -autopause 0 -plr.stats 0 -bs F6 -ld B -audio.enabled "$AUDIO" "$ROOT/fullgame/build/TheCabin_NTSC_F6.bin" > "$OUT/stella.stdout" 2> "$OUT/tia.log" &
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
import -window "$WIN" "$OUT/start.png"
# Record actual visible Stella window on the virtual display, without compositing.
if test "$AUDIO" = 1; then
  ffmpeg -nostdin -hide_banner -loglevel warning -y -f x11grab -draw_mouse 0 -framerate 60 -video_size 960x720 -i "$DISPLAY+0,0" -f pulse -i cabin.monitor -t "$CABIN_SECONDS" -c:a aac -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p "$OUT/gameplay.mp4" > "$OUT/ffmpeg.log" 2>&1 &
else
  ffmpeg -nostdin -hide_banner -loglevel warning -y -f x11grab -draw_mouse 0 -framerate 60 -video_size 960x720 -i "$DISPLAY+0,0" -t "$CABIN_SECONDS" -an -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p "$OUT/gameplay.mp4" > "$OUT/ffmpeg.log" 2>&1 &
fi
VPID=$!
python3 fullgame/stella_agent.py "$OUT/tia.log" fullgame/build/bank3.sym "$WIN" "$OUT/input.csv"
wait "$VPID" || echo RECORDING_FAILED > "$OUT/recording-failure.txt"
import -window "$WIN" "$OUT/end.png"
kill "$SPID" || true
wait "$SPID" || true
python3 fullgame/stella_summary.py "$OUT/tia.log" fullgame/build/bank3.sym "$OUT/summary.json"
if test -s "$OUT/gameplay.mp4"; then
  ffprobe -v error -show_entries format=duration,size:stream=codec_type,width,height,avg_frame_rate -of json "$OUT/gameplay.mp4" > "$OUT/video-info.json"
  if test "$AUDIO" = 1; then ffmpeg -hide_banner -i "$OUT/gameplay.mp4" -vn -af volumedetect -f null - > "$OUT/audio-measure.txt" 2>&1 || true; fi
fi
