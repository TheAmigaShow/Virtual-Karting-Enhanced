# Virtual Karting II Enhanced RTG • Preview 07

These are median rendering times in milliseconds per frame. Lower is better.
Savings are the percentage of Preview 06 rendering time removed.

FS-UAE emulated a 68030 A4000 with AROS. An instrumented build called the
assembled renderer on two frozen views of the second circuit, after 36
simulation steps and at flyover tick 200. Each view and pixel size received
two warm-up frames per run. Two isolated passes ran in opposite build order.
ReadEClock timed 28 frames per case at 320 pixels wide, 24 at 640, 18 at
1280 and 14 at 1920, pooled across both passes.

The timed region includes scene and overlay drawing. It excludes the RTG
upload, game simulation, audio, frame pacing and requester. Host scheduling
affects the results. These figures cannot predict WinUAE or hardware FPS.
The 320 × 200 renderer is unchanged and serves as a noise check.

## Driving

| Resolution | 1×1 P06 | 1×1 P07 | Saved | 2×2 P06 | 2×2 P07 | Saved |
|---|---:|---:|---:|---:|---:|---:|
| 320 × 200 | 7.23 | 6.37 | control | 3.81 | 3.94 | control |
| 320 × 240 | 12.83 | 11.01 | 14.2% | 7.26 | 6.72 | 7.5% |
| 320 × 256 | 14.27 | 10.43 | 26.9% | 7.84 | 7.01 | 10.6% |
| 640 × 480 | 49.22 | 34.66 | 29.6% | 26.66 | 22.21 | 16.7% |
| 1280 × 720 | 139.90 | 94.24 | 32.6% | 66.19 | 54.14 | 18.2% |
| 1920 × 1080 | 291.55 | 204.35 | 29.9% | 144.19 | 113.15 | 21.5% |

## Opening flyover

| Resolution | 1×1 P06 | 1×1 P07 | Saved | 2×2 P06 | 2×2 P07 | Saved |
|---|---:|---:|---:|---:|---:|---:|
| 320 × 200 | 7.52 | 7.17 | control | 4.58 | 4.13 | control |
| 320 × 240 | 12.38 | 9.92 | 19.9% | 5.54 | 4.38 | 20.8% |
| 320 × 256 | 13.28 | 10.05 | 24.3% | 5.86 | 4.80 | 18.0% |
| 640 × 480 | 42.85 | 31.58 | 26.3% | 18.24 | 14.37 | 21.2% |
| 1280 × 720 | 109.22 | 87.30 | 20.1% | 48.51 | 38.08 | 21.5% |
| 1920 × 1080 | 244.29 | 187.13 | 23.4% | 105.02 | 81.76 | 22.2% |

## Image checks

The assembled 06 and 07 programs produced identical indexed pixels in all
35 comparisons. Checks covered a menu, driving and flyover at both pixel
sizes for 320 × 240, 320 × 256, 640 × 480, 641 × 481, 854 × 480,
1280 × 720 and 1920 × 1080. Allocation guards remained intact.
The AGA executable is byte-identical to Preview 06.

The sky reuses repeated rows within each frame at widths divisible by 16.
The original sampler handles other widths. Ground sampling uses a signed
68020+ bit-field extraction in the full-detail and mipmapped spans.
The new loops retain the original fixed-point projection and filtering.

