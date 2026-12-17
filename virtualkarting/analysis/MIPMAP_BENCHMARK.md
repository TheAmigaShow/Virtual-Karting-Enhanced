# Cockpit ground mipmap benchmark

Same AROS20261211/FS-UAE68030 setup; preserved AGA and direct-CGX RTG milestone source vs mip disabled/enabled. Three tracks, both views/sampling modes;16 frames/case, two reverse-order runs;384 frames/build/resolution. Frozen simulation. AGA excludes VBlank pacing; RTG includes flip/palette waits and pacing. Rendering includes RTG lock/unlock. Not hardware or WinUAE FPS. Capture copies excluded.

| Build | Sampling | Milestone render | Mip off render | Mip on render | Change | Milestone total | Mip on total |
|---|---|---:|---:|---:|---:|---:|---:|
|AGA 320x200|1x1|4.66 ms|4.59 ms|4.79 ms|+2.7%|10.21 ms|10.50 ms|
|AGA 320x200|2x2|1.10 ms|1.10 ms|1.19 ms|+8.2%|3.37 ms|3.51 ms|
|RTG 320x200|1x1|4.91 ms|4.91 ms|5.12 ms|+4.2%|20.01 ms|20.02 ms|
|RTG 320x200|2x2|2.85 ms|2.73 ms|3.00 ms|+5.2%|20.03 ms|20.03 ms|
|RTG 320x256|1x1|9.14 ms|9.13 ms|9.74 ms|+6.5%|20.03 ms|20.23 ms|
|RTG 320x256|2x2|4.43 ms|4.53 ms|4.55 ms|+2.7%|20.03 ms|20.03 ms|

All captured mip-disabled frames match the milestone. Overhead frames and simulation traces match with either setting. Filtering intentionally changes cockpit ground pixels. Totals between AGA and RTG are not comparable: only RTG totals include display synchronisation.
