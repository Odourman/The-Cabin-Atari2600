#!/usr/bin/env bash
set -euo pipefail
mkdir -p evidence
ROM="$PWD/build/TheCabin_VINE_GEOMETRY_POC1_NTSC_4K.bin"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
stella -fullscreen 1 -vsync 0 -video software -autopause 0 -bs 4K -audio.enabled 0 "$ROM" >evidence/stella-stdout.log 2>evidence/stella-stderr.log &
PID=$!
trap 'kill "$PID" 2>/dev/null || true; wait "$PID" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  if ! kill -0 "$PID" 2>/dev/null; then echo 'Stella closed early'; cat evidence/stella-stderr.log; exit 2; fi
  if xdotool search --onlyvisible --pid "$PID" 2>/dev/null | grep -q .; then break; fi
  sleep .2
done
sleep .5
ffmpeg -hide_banner -loglevel warning -y -f x11grab -draw_mouse 0 -framerate 30 -video_size 960x720 -i "$DISPLAY+0,0" \
  -t 25 -an -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -movflags +faststart \
  evidence/TheCabin_VINE_GEOMETRY_POC1_NTSC_25s.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 evidence/TheCabin_VINE_GEOMETRY_POC1_NTSC_25s.mp4
