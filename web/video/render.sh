#!/bin/sh
set -eu

output_dir=video/out
mkdir -p "$output_dir"
scratch=$(mktemp -d "$output_dir/.render.XXXXXX")
trap 'rm -rf "$scratch"' EXIT

remotion render video/index.tsx PeakwiseLaunch "$scratch/picture.mp4" \
  --public-dir=video/public --jpeg-quality=94 --muted "$@"

# Mux the original AAC track to preserve its exact duration in the MP4.
ffmpeg -v error -i "$scratch/picture.mp4" -i video/public/peakwise-score.m4a \
  -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart -t 59 "$scratch/peakwise-launch.mp4"
mv -f "$scratch/peakwise-launch.mp4" "$output_dir/peakwise-launch.mp4"
