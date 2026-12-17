# RTG 320x200 fixed-state benchmark

FS-UAE/AROS, same 68030 configuration, three tracks, two views, three repeated runs. Each case warms up twice and measures 32 frames. Camera/simulation traces match byte-for-byte across all six runs. Values are medians of the three per-run track averages.

| View | Sampling | Old render ms | New render ms | Ratio | Old upload ms | New upload ms |
|---|---|---:|---:|---:|---:|---:|
| cockpit | 1x1 | 4.37 | 19.36 | 4.43 | 8.89 | 8.83 |
| cockpit | 2x2 | 2.37 | 9.07 | 3.82 | 8.84 | 8.82 |
| overhead | 1x1 | 11.23 | 25.44 | 2.26 | 9.05 | 8.82 |
| overhead | 2x2 | 3.67 | 13.88 | 3.78 | 8.79 | 8.83 |

This is a substantial rendering regression. Upload is broadly unchanged. These measurements exclude startup, audio and VBlank/presentation waiting and must not be presented as game FPS or real 68030/WinUAE performance.

Isolated new-renderer build permits height 200; production preview minimum remains 240. Native viewport projection/scaled-overlay policy retained, so output images are not pixel-identical to legacy 320x200. No shader/loop optimisation added.

The first exploratory wall-clock (GetSysTime) run had a backwards jump and was discarded. All reported runs use ReadEClock. Published packages and milestone executables were not changed.
