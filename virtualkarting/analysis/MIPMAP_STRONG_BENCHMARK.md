# Stronger ground filter comparison

AROS/FS-UAE 68030. Previous gentle / off / stronger, frozen same simulation, three tracks, cockpit and overhead, 1x1/2x2; two reverse-order repetitions,384 frames per variant/resolution. AGA totals exclude VBlank, RTG totals include waits; not WinUAE/hardware FPS. Notice remains idle in timed cases.

|Build|Sampling|Previous render|Stronger render|Change|Previous total|Stronger total|
|---|---|---:|---:|---:|---:|---:|
|AGA320x200|1x1|5.20ms|5.00ms|-0.20ms|11.09ms|10.63ms|
|AGA320x200|2x2|1.15ms|1.28ms|+0.12ms|3.40ms|3.72ms|
|RTG320x200|1x1|4.88ms|5.03ms|+0.15ms|20.04ms|20.03ms|
|RTG320x200|2x2|2.88ms|2.79ms|-0.10ms|20.02ms|20.03ms|
|RTG320x256|1x1|9.57ms|9.67ms|+0.11ms|20.24ms|20.02ms|
|RTG320x256|2x2|4.66ms|4.89ms|+0.23ms|20.03ms|20.02ms|

Off reproduces the original images; the saved gentle version reproduces its earlier captured images. Overhead and simulation traces remain identical. Stronger filtering intentionally changes a wider cockpit ground band. No additional texture memory.

Average render deltas range from -0.20 to +0.23ms. Emulator/host variation is visible; negative changes are not evidence of a filtering speed optimisation. RTG paced totals stay near20ms. AGA totals omit VBlank.
