# Native 320x256 fast-span benchmark

Same FS-UAE/AROS config; 3 tracks, 2 views, 2 modes, 3 repeats; 576 measured frames per build. Native projection and final frame identical; all simulation/camera traces identical. ReadEClock timings exclude startup, audio and VBlank waiting. Not hardware/WinUAE FPS.

| View | Mode | R2 render ms | Fast render ms | Reduction |
|---|---|---:|---:|---:|
| cockpit | 1x1 | 25.50 | 11.33 | 55.6% |
| cockpit | 2x2 | 11.94 | 5.59 | 53.2% |
| overhead | 1x1 | 33.54 | 13.79 | 58.9% |
| overhead | 2x2 | 18.16 | 7.92 | 56.4% |
