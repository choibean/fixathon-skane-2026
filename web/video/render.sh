#!/bin/sh
set -eu

output_dir=video/out
composition=PeakwiseLaunch
output=peakwise-launch.mp4
score=peakwise-score.m4a

if [ "${1:-}" = "--glass" ]; then
  composition=PeakwiseGlassLaunch
  output=peakwise-glass-launch.mp4
  score=peakwise-glass-score.m4a
  shift
fi

mkdir -p "$output_dir"
scratch=$(mktemp -d "$output_dir/.render.XXXXXX")
trap 'rm -rf "$scratch"' EXIT

remotion render video/index.tsx "$composition" "$scratch/picture.mp4" \
  --public-dir=video/public --jpeg-quality=94 --muted "$@"

# Mux the original AAC track to preserve its exact duration in the MP4.
ffmpeg -v error -i "$scratch/picture.mp4" -i "video/public/$score" \
  -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart -t 59 "$scratch/$output"
mv -f "$scratch/$output" "$output_dir/$output"
