# Peakwise launch film

The Remotion composition is 1920 × 1080 at 30 fps. It runs for 1,770 frames, or exactly 59 seconds.

| Start | Chapter |
|---|---|
| 0:00.0 | The problem |
| 0:15.5 | Factory startup |
| 0:26.5 | Air leakage |
| 0:38.5 | Savings |
| 0:54.0 | Peakwise end card |

Both demos use their original scene components and playback durations. The problem and savings figures come from the corresponding demo pages. The original instrumental score and sound effects are bundled locally.

From `web/`, run `npm run video:studio` to edit the composition. With FFmpeg installed, run `npm run video:render` to export `video/out/peakwise-launch.mp4`. Run `python video/score.py` with NumPy and FFmpeg installed to regenerate the audio.

## Liquid-glass cut

`PeakwiseGlassLaunch` keeps the same 59-second runtime and demo timings. Its animated figures use [numbers_2.md](../../notes/numbers_2.md) and [upperlimitdata.md](../../notes/upperlimitdata.md). The savings chapters distinguish the single-site estimate, the three-industry adoption scenario, and the unverified ceiling for EU small and mid-sized manufacturers.

Run `npm run video:render -- --glass` to export `video/out/peakwise-glass-launch.mp4`. With NumPy and FFmpeg installed, run `python video/score.py --glass` and `python video/glass/render_optic.py` to regenerate the score and refractive glass loop.
