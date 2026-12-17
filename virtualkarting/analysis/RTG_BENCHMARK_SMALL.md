# R4 small-mode comparison

Two runs per resolution, three tracks, both views and render modes, 16 measured frames per case. EClock timing. Same simulation traces; images differ with native resolution/projection. Excludes startup, audio and VBlank waits. Emulator timing, not WinUAE FPS.

| View | Mode | 200 render/upload ms | 240 render/upload ms | 256 render/upload ms |
|---|---|---:|---:|---:|
| cockpit | 1x1 | 4.45 / 9.20 | 10.75 / 11.04 | 10.52 / 11.10 |
| cockpit | 2x2 | 2.52 / 9.30 | 5.04 / 10.66 | 4.99 / 11.08 |
| overhead | 1x1 | 11.70 / 9.05 | 13.23 / 11.10 | 13.31 / 11.29 |
| overhead | 2x2 | 3.81 / 9.09 | 7.96 / 11.44 | 8.05 / 11.65 |
