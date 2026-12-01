#!/usr/bin/env bash
#
# Capture the showcase media for Sloth Suite.
#
# The app has a snapshot mode of its own, so this script does not need a
# harness: it asks the real app to render itself and saves what comes back.
#
#   ./scripts/capture-media.sh [output-dir]
#
# The backend has to be running for the reader and the audio shots; the
# library, notes and review shots need only the app.
#
set -euo pipefail

OUT="${1:-docs/media}"
APP="build/Sloth Suite.app/Contents/MacOS/SlothSuite"

if [ ! -x "$APP" ]; then
  echo "build the app first: ./build.sh" >&2
  exit 1
fi

mkdir -p "$OUT"

shot() {
  local name="$1" module="$2"; shift 2
  echo "→ $name"
  "$APP" --snapshot "$module:$OUT/$name" --dark "$@"
}

shot 01-library.png        library
shot 02-reader.png        reader   --action opendocument
shot 03-notes.png         notes    --action quotenote
shot 04-review.png        review
shot 05-reader-popout.png popout   --action opendocument
shot 06-audio.png         audio    --action opendocument

echo
echo "screenshots in $OUT"
echo
echo "For the scroll animation, capture a frame per step and let ffmpeg make the video:"
echo
echo "  for n in 0 110 220 330 440 550 660 770 880 990 1100 1210 1320; do"
echo "    $APP --snapshot reader:frames/frame\$n.png --dark --action readerstep --amount \$n"
echo "  done"
echo
echo "  ffmpeg -y -framerate 8 -i frames/frame%04d.png -c:v libx264 -pix_fmt yuv420p \\"
echo "    -crf 23 -preset slow -movflags +faststart sloth-demo.mp4"
echo "  ffmpeg -y -i sloth-demo.mp4 -vf \"fps=10,scale=900:-1:flags=lanczos,split[a][b];\\"
echo "    [a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=3\" \\"
echo "    -loop 0 sloth-demo.gif"
