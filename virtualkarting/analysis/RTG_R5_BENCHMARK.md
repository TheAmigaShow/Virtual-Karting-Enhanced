# R5 renderer benchmark

R4 vs R5 renderer only, before requested unscaled player change. Same frozen simulation and final full-frame bytes per resolution. Two runs each at 320x240/256, one at other sizes; 3 tracks, 8 frames/case. EClock FS-UAE/AROS; excludes startup/audio/VBlank. Not hardware or WinUAE FPS.

| Resolution | View | Mode | Before ms | After ms | Render reduction |
|---|---|---|---:|---:|---:|
| 320x200 | cockpit | 1x1 | 4.50 | 4.79 | -6.3% |
| 320x200 | cockpit | 2x2 | 2.41 | 2.56 | -6.2% |
| 320x200 | overhead | 1x1 | 11.97 | 12.01 | -0.3% |
| 320x200 | overhead | 2x2 | 3.55 | 3.82 | -7.8% |
| 320x240 | cockpit | 1x1 | 9.96 | 9.31 | 6.5% |
| 320x240 | cockpit | 2x2 | 5.18 | 4.82 | 7.0% |
| 320x240 | overhead | 1x1 | 12.56 | 12.24 | 2.5% |
| 320x240 | overhead | 2x2 | 7.18 | 7.21 | -0.3% |
| 320x256 | cockpit | 1x1 | 10.99 | 10.47 | 4.8% |
| 320x256 | cockpit | 2x2 | 5.18 | 5.18 | 0.1% |
| 320x256 | overhead | 1x1 | 14.04 | 13.03 | 7.2% |
| 320x256 | overhead | 2x2 | 7.98 | 8.38 | -5.1% |
| 640x480 | cockpit | 1x1 | 90.64 | 35.13 | 61.2% |
| 640x480 | cockpit | 2x2 | 43.39 | 15.68 | 63.9% |
| 640x480 | overhead | 1x1 | 135.55 | 44.80 | 67.0% |
| 640x480 | overhead | 2x2 | 68.27 | 26.14 | 61.7% |
| 1280x720 | cockpit | 1x1 | 279.84 | 103.67 | 63.0% |
| 1280x720 | cockpit | 2x2 | 127.40 | 44.63 | 65.0% |
| 1280x720 | overhead | 1x1 | 440.20 | 140.55 | 68.1% |
| 1280x720 | overhead | 2x2 | 227.42 | 72.15 | 68.3% |
