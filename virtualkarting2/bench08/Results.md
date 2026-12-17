# Virtual Karting II Enhanced • AGA Preview 08

The table shows median milliseconds spent drawing one frame and producing
the eight display bitplanes in Chip RAM. Lower is better.

## 2×2 results

| View | Preview 07 path | Direct C2P alone | Ground change alone | Both in Preview 08 | Time saved |
|---|---:|---:|---:|---:|---:|
| F2 driving | 8.70 | 4.86 | 8.38 | 4.48 | 48.5% |
| F2 flyover | 9.41 | 5.12 | 8.19 | 3.84 | 59.2% |
| F4 driving | 9.02 | 4.83 | 8.61 | 4.29 | 52.5% |
| F4 flyover | 9.41 | 5.15 | 8.26 | 4.00 | 57.5% |

The direct path feeds the 160 × 100 scene to a fixed-size version of
Mikael Kalms’ 2×2 converter. It draws the HUD and cockpit at 320 × 200
in the resulting planes. Flyovers skip those overlays. The ground loops
use BFEXTS for signed coordinates in the base texture and four mip levels.

## 1×1 results

| View | Preview 07 path | Preview 08 sky reuse | Time saved |
|---|---:|---:|---:|
| F2 driving | 11.14 | 10.75 | 3.5% |
| F2 flyover | 12.44 | 12.10 | 2.8% |
| F4 driving | 10.69 | 10.03 | 6.1% |
| F4 flyover | 12.03 | 12.00 | 0.3% |

Adjacent output lines share one source sky row. The renderer samples the
curved panorama once per pair and copies the finished row in Fast RAM.
Small differences, especially the F4 flyover, are within timing noise.

## How to interpret the figures

FS-UAE ran AROS on an emulated A1200 with a 68030, 2 MB Chip RAM and
8 MB Fast RAM. One instrumented executable rotated the starting variant
on every pass through the six cases, with the Extra ground filter.
Driving used a fixed pose after 36 simulation steps. The flyover used
tick 200. Each of three runs discarded two warm-ups and retained 30
samples per case, giving 90 timings per table cell.

ReadEClock measured scene drawing, overlays and conversion to a Chip RAM
back buffer. The benchmark excludes simulation, audio, display swaps and
waiting for vertical blank. Host scheduling and emulated memory timing
affect these figures. They do not predict frame rates on WinUAE or a
physical 68030, especially for read-modify-write operations in Chip RAM.

## Image checks

The assembled Preview 07 and 08 AGA executables produced byte-identical
64,000-byte display buffers for all 136 comparisons across all six
circuits. They covered intro, menu, flyover, driving, steering, both pixel
sizes, all filter settings, filter labels, results and the return to menu.
The RTG binary is byte-identical to Preview 07.

