from show import read
d=read(['run1','run2','run3'])
print('''# Virtual Karting II Enhanced • AGA Preview 08

The table shows median milliseconds spent drawing one frame and producing
the eight display bitplanes in Chip RAM. Lower is better.

## 2×2 results

| View | Preview 07 path | Direct C2P alone | Ground change alone | Both in Preview 08 | Time saved |
|---|---:|---:|---:|---:|---:|''')
views=['F2 driving','F2 flyover','F4 driving','F4 flyover']
for p,name in enumerate(views):
 a,b,c,e=[d[p,i][2] for i in (2,3,5,4)]
 print(f'| {name} | {a:.2f} | {b:.2f} | {c:.2f} | {e:.2f} | {100*(1-e/a):.1f}% |')
print('''
The direct path feeds the 160 × 100 scene to a fixed-size version of
Mikael Kalms’ 2×2 converter. It draws the HUD and cockpit at 320 × 200
in the resulting planes. Flyovers skip those overlays. The ground loops
use BFEXTS for signed coordinates in the base texture and four mip levels.

## 1×1 results

| View | Preview 07 path | Preview 08 sky reuse | Time saved |
|---|---:|---:|---:|''')
for p,name in enumerate(views):
 a,b=[d[p,i][2] for i in (0,1)]
 print(f'| {name} | {a:.2f} | {b:.2f} | {100*(1-b/a):.1f}% |')
print('''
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
''')
