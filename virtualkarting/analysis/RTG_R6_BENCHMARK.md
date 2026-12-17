# R6 composition benchmark

R5 vs R6; same unscaled artwork, exact final frames and simulation traces. Two runs in reversed build order, 3 tracks,16 frames per view/mode per run (384 frames/build/resolution). FS-UAE/AROS EClock; excludes startup/audio/VBlank waits. Not hardware/WinUAE FPS.

| Mode | View | Sampling | R5 ms | R6 ms | Reduction |
|---|---|---|---:|---:|---:|
| 320x240 | cockpit | 1x1 | 9.62 | 8.39 | 12.8% |
| 320x240 | cockpit | 2x2 | 4.64 | 3.69 | 20.4% |
| 320x240 | overhead | 1x1 | 11.96 | 10.68 | 10.6% |
| 320x240 | overhead | 2x2 | 7.34 | 6.26 | 14.7% |
| 320x256 | cockpit | 1x1 | 10.41 | 9.01 | 13.4% |
| 320x256 | cockpit | 2x2 | 5.06 | 4.23 | 16.5% |
| 320x256 | overhead | 1x1 | 13.11 | 11.65 | 11.2% |
| 320x256 | overhead | 2x2 | 7.70 | 7.08 | 8.0% |
