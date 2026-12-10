#!/usr/bin/env bash
# Generate a visual QA contact sheet (4x3 grid of evenly sampled frames) from any video.
# Usage: ./scripts/make_contact_sheet.sh <input_video> <output_png> [cols] [rows]
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage: $0 <input_video> <output_png> [cols=4] [rows=3]" >&2
  exit 1
fi

INPUT="$1"
OUTPUT="$2"
COLS="${3:-4}"
ROWS="${4:-3}"
TOTAL=$((COLS * ROWS))

DURATION=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$INPUT")
FPS_SAMPLE=$(awk -v d="$DURATION" -v n="$TOTAL" 'BEGIN { if (d <= 0) print 1; else printf "%.6f", n / d }')

mkdir -p "$(dirname "$OUTPUT")"

# Use drawtext timestamp overlay if ffmpeg was compiled with libfreetype; otherwise clean padded tile
if ffmpeg -hide_banner -filters 2>/dev/null | grep -q " drawtext "; then
  VF="fps=${FPS_SAMPLE},scale=360:-1,drawtext=text='%{pts\:hms}':x=10:y=10:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.65,tile=${COLS}x${ROWS}:padding=6:margin=6:color=black"
else
  VF="fps=${FPS_SAMPLE},scale=360:-1,tile=${COLS}x${ROWS}:padding=6:margin=6:color=black"
fi

ffmpeg -y -v error -i "$INPUT" -vf "$VF" -frames:v 1 "$OUTPUT"

echo "Saved ${COLS}x${ROWS} contact sheet -> $OUTPUT (duration=${DURATION}s)"
