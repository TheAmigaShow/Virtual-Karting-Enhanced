# Extra filter and flyover benchmark

Native AROS/FS-UAE, A4000/68030 test configuration; active direct CGX for RTG. Three tracks, cockpit/overhead and three scripted flyover poses, both sampling modes, 16 frames per case, two reversed-order repeats. Relative emulator measurements, not hardware or user WinUAE FPS. AGA timings exclude VBlank; RTG frame totals include pacing. Previous AGA is the preserved stronger-filter milestone; previous RTG retains the delivered all-resolution object optimisation.

All cockpit Strong captures match the previous build exactly. All overhead captures are unchanged. Flyover Off matches the previously unfiltered flyover. Simulation traces and camera/texture state match across settings.

|Mode|View|Sampling|Previous render|Strong render|Extra render|Previous total|Extra total|
|---|---|---|---:|---:|---:|---:|---:|
|AGA 320x200|cockpit|1x1|4.76 ms|4.59 ms|5.25 ms|10.36 ms|11.35 ms|
|AGA 320x200|cockpit|2x2|1.25 ms|1.23 ms|1.30 ms|3.54 ms|3.59 ms|
|AGA 320x200|flyover|1x1|5.29 ms|6.46 ms|6.76 ms|10.91 ms|12.82 ms|
|AGA 320x200|flyover|2x2|1.44 ms|1.97 ms|2.03 ms|3.37 ms|3.89 ms|
|RTG 320x200|cockpit|1x1|4.83 ms|5.29 ms|5.20 ms|20.03 ms|20.47 ms|
|RTG 320x200|cockpit|2x2|2.75 ms|3.22 ms|2.85 ms|20.03 ms|20.03 ms|
|RTG 320x200|flyover|1x1|5.78 ms|6.37 ms|6.73 ms|20.17 ms|20.10 ms|
|RTG 320x200|flyover|2x2|2.74 ms|3.09 ms|3.07 ms|20.02 ms|20.02 ms|
|RTG 320x256|cockpit|1x1|10.69 ms|9.72 ms|9.41 ms|23.14 ms|20.02 ms|
|RTG 320x256|cockpit|2x2|5.06 ms|4.59 ms|4.71 ms|20.02 ms|20.03 ms|
|RTG 320x256|flyover|1x1|9.46 ms|10.31 ms|10.41 ms|20.59 ms|20.17 ms|
|RTG 320x256|flyover|2x2|3.89 ms|4.88 ms|4.72 ms|20.08 ms|20.03 ms|

Extra uses four prefiltered levels and still one texture lookup per sample. This compares frozen scenes, not a full-race distribution. Small timing differences and paced totals are sensitive to host scheduling. The flyover comparison adds filtering where the previous build had none.
