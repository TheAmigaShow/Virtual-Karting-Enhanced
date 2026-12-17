# Virtual Karting Enhanced — engineering manual

These notes follow the renderer through several development stages. Paths to
runtime packages, captured test data and local build directories refer to the
private development tree. For the public repository see [Building locally](../BUILDING.md).

## Final checkpoint

The [current-track build](work/track-stream/prototype/) is the final VK1
source snapshot. See the [development summary](DEVELOPMENT_JOURNAL.md) and
[track memory measurements](analysis/TRACK_STREAM_MEMORY.md). References to
the base prototype and experimental versions below record earlier decisions.

## Architecture and source map

This is a reverse-engineering project, not the original game's source tree.
Original hunks, assets and recovered logic are integrated with replacement
display/rendering code. Addresses in disassembly reports are hunk-relative.
See the [session integration notes](analysis/NATIVE_SESSION_INTEGRATION.md).

| Area | Main files | Responsibility |
|---|---|---|
| RTG application | `prototype/vk_live_rtg.s` | Libraries, screen, main loop, input, output and cleanup |
| Scene bridge | `prototype/rtg_scene_bridge.s` | Legacy/native render dispatch, scene composition |
| Variable layout | `prototype/rtg_layout.c`, `rtg_object.c`, `rtg_hud.c`, `rtg_player.c` | Projection, sampling, prepared artwork and clipping |
| Fast spans | `prototype/rtg_fast320.s` | 68030 ground/sky/affine spans and composition loops |
| Session | `prototype/native_session.s` | Race/menu/results integration |
| Direct display | `prototype/rtg_direct.s` | P96/CGX locks, buffer ownership, flips and cleanup |
| AGA display | `prototype/vk_display_integration.s`, `vendor/kalms-c2p/` | Planar conversion, overlays and display hardware |
| Packaging | `tools/package_rtg_direct.py`, `tools/package_rtg_viewport_preview.py` | Runtime-only archives |

Integration reports: [session](analysis/NATIVE_SESSION_INTEGRATION.md),
[music](analysis/MUSIC_INTEGRATION.md), [controls](analysis/CONTROLS_INTEGRATION.md),
[settings](analysis/SETTINGS_INTEGRATION.md).

## Rendering and image invariants

1×1 samples at full resolution. Solid 2×2 is a lower-sampling mode, preserving
sharp software HUD/player composition; it is not the original black checkerboard.
Keep sampling and presentation changes separate when assessing performance.

RTG 320×200 retains the legacy assembly scene path. Other selected dimensions
use the variable-resolution path and render all rows. At 320×200/240/256 the
HUD and player artwork remain unscaled. Higher modes use prepared scaled HUD
and player artwork, with wider scene coverage for widescreen modes. Menu/title
artwork keeps its proportions and black borders. The bent sky is preserved.

AGA converts to planar output; 2×2 has its dedicated conversion/composition
path. R6 RTG renders into Fast RAM, then uploads through WriteChunkyPixels.
Changing the resolution changes sample count and composition cost; timings at
320×200 cannot stand in for 320×256 or a widescreen mode.

## Direct RTG contract

The experimental builder copies source into `work/rtg-direct/prototype` and
applies integration changes there. Edit the original module and builder,
not the generated copy. Production R6 source integration remains separate.

Try `Picasso96API.library` v2, then `cybergraphics.library` v40. Validate indexed
8-bit format, dimensions, pitch and address. Legacy 320×200 needs a 320-byte
pitch; native rendering accepts the validated driver pitch. Unsupported
capabilities retain the R6 buffered path.

Lifecycle: allocate screen buffers → lock hidden bitmap → point renderer at
the mapping → draw → restore Fast RAM pointers → unlock → switch buffers →
consume safe/display replies before reuse. No graphics-library calls while
locked. Never retain or dereference a mapping after unlock. Restore the original
screen bitmap before freeing buffers and closing the screen/libraries.

Refresh the selected bitmap's palette after a flip: the tested AROS driver
otherwise displayed black. This refresh and flip waits are counted in
presentation timing. Skip the old extra WaitTOF after a completed direct flip.

This removes the application's final gameplay staging upload. It does not
eliminate textures/prepared assets in Fast RAM, nor prove that a driver has no
internal copies. Legacy 320×200 2×2 still samples into a compact 160×100 scene
buffer, then expands into the hidden RTG bitmap. Menus/results retain their
buffered path. Exit takes one diagnostic snapshot copy.

`direct-status.bin` contains three big-endian 32-bit integers: setup success
(1/0), backend (1 CGX / 2 P96, meaningful on success), direct-rendered frame count.
Check this before attributing a user's benchmark to direct rendering.

## Build and package

Run from the project root. Python dependencies are in `requirements.txt` and
the existing `.venv`; Vasm lives at `toolchain/vasm/vasmm68k_mot`. Variable RTG
code uses the local m68k GCC 14 cross compiler with `-m68030 -O2` and freestanding
flags, specified by the builder. Do not substitute a host compiler for target code.

With the prepared assets and toolchain present:

```sh
.venv/bin/python tools/build_rtg_viewport.py
.venv/bin/python tools/build_rtg_direct.py
.venv/bin/python tools/package_rtg_direct.py
```

The first command regenerates R6's variable-layout include and fixtures. The
second builds the normal experimental executable plus fixed-mode AROS tests.
The third packages four runtime files and checks payload hashes, absence of the
test library path, and preservation of the AGA/R6 baseline binaries.
Do not run historical package scripts indiscriminately: their output names and
scope belong to earlier checkpoints. Never overwrite a milestone to rebuild it.

Test executables bypass ASL and use the isolated AROS library path; the delivered
experimental executable uses the normal requester and library names. Runtime
launcher `VirtualKarting-RTG` expects its payload to be named `VK-Intro-RTG`.
All runtime files stay together in a drawer; no DH0-root installation is needed.

Development snapshots contain source and prepared inputs, but not compiler or
emulator installations. A fresh-machine setup is separate from the build steps
above; see [build notes](../BUILDING.md).

## Validation and measurement

Use routine-level CPU/pixel checks for rendering changes and native emulator
checks for display lifecycle. API mocks cannot establish native driver support.
The direct API fixture is `prototype/rtg_direct_test.s`; assemble it to
`build/rtg_direct.hunk` with Vasm's `-m68030 -Fhunkexe -Iprototype` options, then
run `.venv/bin/python tools/verify_rtg_direct.py`.

Direct native smoke tests use `tools/test_rtg_direct_native.py` with
`VK-Direct-RTG-Test` or `VK-Direct-RTG-Test-256`. Run emulators sequentially:
they share Xvfb :99, the test drive and startup sequence. Test configuration
`emulation/aros-direct-full.fs-uae` uses matching AROS 20261211 ROM/libraries;
the older minimal ROM lacks the required CGX API. Do not replace the user's
WinUAE configuration with the test configuration.

`tools/benchmark_rtg_direct.py` runs paired R6/direct tests at 320×200 and
320×256; `tools/read_rtg_direct_benchmark.py` reads the results. The runner skips
existing captures, so archive/move old output before an intentional new run.
Three tracks, two views, both sampling modes, 16 measured frames/case, two runs
in reverse build order: 384 measured frames/build/resolution. Simulation is
frozen. Final pixel dumps and traces must match. This is final-frame parity,
not an assertion that every intermediate frame was captured and compared.

ReadEClock uses 709379 Hz in these tests. Separate render, presentation and extra
pacing. Direct render includes lock/unlock; presentation includes flip waits and
palette refresh. Totals exclude startup/audio/simulation and are not pure CPU
costs. Do not infer physical 68030 or WinUAE FPS from FS-UAE measurements.

Evidence: [direct comparison](analysis/RTG_DIRECT_BENCHMARK.md),
[AGA/RTG comparison](analysis/AGA_RTG_320_BENCHMARK.md).
The last report uses the earlier minimal-ROM environment; compare builds within
each report, not absolute timings between the two environments.

## Remaining work and maintenance

### Cockpit ground mipmap experiment

`tools/build_mipmap.py` derives an isolated tree in `work/mipmap/prototype` from
the direct RTG integration and preserved AGA source. It builds `VK-Mipmap-AGA`
and `VK-Mipmap-RTG`; the latter retains the existing P96/CGX direct/fallback
paths. Stable executable names and milestone archives are not replaced.
The generator is the source of the experimental integration; generated files
in `work/mipmap` are not hand-maintained. Run `python tools/build_mipmap.py`
with the optional dependencies in `requirements-mipmap.txt` installed; CPU
tests use the existing `.venv`/Unicorn installation.
The builder retains the prepared `build/rtg_layout.i` byte-for-byte for the
normal native RTG projection path. Regenerate that include with the normal
viewport builder only when intentionally changing the baseline renderer.
`prototype/mipmap_edges.c` is compiled separately for odd-sized 2×2 edge rows;
its symbols have a separate prefix. Regular spans dispatch LOD in assembly.
This separation avoids register-allocation changes in the existing C renderer.

F8 or G edge-toggles filtering, initially enabled and not persisted. Only perspective
cockpit ground spans select mips; overhead and flyover paths are excluded.
Keep full-precision coordinate accumulation and original signed/linear texture
wrapping, then map the resulting address into a compact level. This matters
because replacing the original addressing with independently wrapped X/Y
coordinates changes the image near wrap boundaries.

The source map is 512×1024. Levels 256×512 and 128×256 add160KiB/track,
480KiB across the three embedded tracks. Host generation averages each2×2/4×4
source RGB block independently and quantises to existing ground colours. Maps
contain translated display indices; no extra runtime palette lookup is needed.
Track load selects the matching immutable map pointers. No runtime filtering
or disk cache is introduced.

LOD uses the maximum absolute U/V increments along a screen sample, normalised
to texels. Thresholds are1 and2 texels/sample; 2×2 uses its larger sample step.
The stronger revision halves the original2/4 thresholds: a one-level filtering
bias that broadens the affected band without new maps or extra per-pixel reads.
Selection is once per span, not per pixel. Resolution and camera projection
therefore determine the affected band: no scanline numbers are hard coded.
This first prototype estimates horizontal footprint only, not a full anisotropic
or vertical perspective footprint. Two levels reduce aliasing but cannot remove
all horizon shimmer. There is no blending, dither or temporal accumulation.

Verification tools: `verify_mipmap.py` (68030 spans and actual F8 handler),
`verify_mipmap_executables.py` (the linked games' full F8/G input chain and ground
entry points, run automatically by the builder),
`verify_mipmap_resolution.py` (independent projection/LOD oracle, odd edges and
pitch guards), `check_mipmap_quality.py` (synthetic sub-texel motion diagnostic),
`benchmark_mipmap.py` / `read_mipmap_benchmark.py` (paired milestone/off/on),
and `test_mipmap_native.py` (driving, F8/G, 1/2 and Esc). Run native tools sequentially.
Benchmark captures live in `analysis/mipmap-bench`; the runner skips existing
captures, so retain and move old captures before a new measurement series.
Frame capture copies occur outside timed intervals. AGA totals omit VBlank
pacing; direct RTG totals include presentation waits, so compare variants within
each backend rather than treating these totals as an AGA-versus-RTG FPS test.

The filter-feedback update adds a 100-gameplay-frame GROUND FILTER ON/OFF
panel after each toggle. Prepared indexed/planar text is composited after the
scene (AGA: after each back-buffer C2P; RTG: before unlocking the bitmap).
It makes no OS calls while RTG is locked. The panel uses actual pitch and
height in native RTG modes, including padded pitch and odd centring; it doubles
at widths >=640. No ground sampling or mip thresholds changed. Once expired,
the panel path is a counter check/return. The original renderer benchmarks predate
this transient overlay. The stronger-filter benchmark measures the current
frame path with the notice idle; the active transient panel has not been timed.
See analysis/MIPMAP_STRONG_BENCHMARK.md and tools/benchmark_mipmap_strong.py
for the paired previous-filter/off/stronger comparison.

### Ongoing work

Native P96, requester-to-race integration, higher-mode direct rendering and
broader driver testing remain. Other backlog: persistent bitmap disk caching,
extended object-culling audit, full race/results and unusual-camera coverage,
and a combined AGA/RTG launcher. See the historical completion plan
and resolution plan, interpreted alongside
this current status and the journal.

For each significant change: update this manual when contracts or procedures
change, append findings and evidence to the journal, and retain old measurements
with their configuration. At requested milestones preserve exact runtime ZIPs,
source/prepared inputs, tools, evidence and per-file SHA-256 manifests. Check
archive integrity and previous milestone hashes; do not silently promote an
experimental backend to fully validated status.


### Accepted stronger-filter milestone — 11 December 2026

User accepted the stronger filter and requested both AGA and RTG be preserved.
The exact delivered VirtualKarting-StrongerFilter.zip is the runtime baseline
in milestones/2026-12-11-stronger-filter. Source/prepared assets, paired benchmark
captures, manual/journal and SHA-256 manifests are preserved alongside it.
Use this baseline for future work; do not overwrite its binaries or archives.
Acceptance does not imply native P96 or all higher-resolution configurations
have been benchmarked. See analysis/RTG_1080P_AUDIT.md for the current read-only
high-resolution audit and specific remaining optimisation candidates.


### RTG object optimisation after the milestone

The current RTG successor is built by tools/build_rtg_object_allres.py from the
accepted stronger-filter snapshot into work/rtg-object-allres. The root prototype
and prepared build/rtg_layout.i remain the older baseline: do not rebuild latest
RTG through build_mipmap.py or package_latest.py and accidentally revert this
change. Use tools/package_rtg_objects_allres.py after the paired benchmark and
verification tools. AGA remains the exact accepted milestone binary.

All supported widths<=1920 use the object offset-table and quotient/remainder
row stepping formerly limited to320x240/256. Static1920-long scratch is7680B,
shared by sequential object draws. No per-frame allocation, no large stack
array; this function is not reentrant. Preserve source transparency before
palette mapping, clipping and 2x2 odd-edge rules. High-resolution HUD/player
composition and ground/sky code are otherwise unchanged.

CPU/host pixel parity: tools/verify_rtg_objects_allres.py; linked mip/input
regression: tools/verify_rtg_objects_mipmap.py. Native frozen-scene benchmark:
tools/benchmark_rtg_objects_allres.py and tools/read_rtg_objects_allres_benchmark.py.
Results distinguish object subset, whole renderer and frame/presentation waits.
Local AROS did not expose Z3 RAM to allocations in the A1200 test setup. The
native high-resolution benchmark uses A4000/68030 with64MB motherboard RAM,
8MB Z2,16MB configured Z3 and16MB RTG; Xvfb1920x1080. Large capture arrays are
benchmark-only. Compare old/new within this config, not prior absolute timings.

### Extra filter and opening flyover — 11 December 2026

The current successor for BOTH backends is built with
`tools/build_filter_extra.py` into `work/filter-extra`, producing `VK-Filter-AGA`
and `VK-Filter-RTG`. It copies the prepared all-resolution object layout from
`work/rtg-object-allres`; do not regenerate it through an older builder. Normal
RTG retains its requester, P96/CGX paths and buffered fallback. The test binaries
with forced modes/library paths must never be packaged as the normal game.

F8/G now cycles byte states 0 Off, 1 Strong, 2 Extra, with Extra the startup
default. Not persisted. Existing key debounce remains. Strong's cockpit output
matches the accepted two-level filter. Extra keeps the first two textures exact,
adds 8x8 and 16x16 source-block levels, and uses fixed-point footprint thresholds
43691, 87382, 174763, 349526 (approximately 2/3, 4/3, 8/3, 16/3 texels/sample).
The 2/3 threshold ratio extends coverage approximately 50% farther below the
horizon; it does not halve render resolution or use fixed screen rows. Camera
height, horizon, projection and sampling mode continue to determine coverage.

Mip offsets are 0, 131072, 163840, 172032; each track uses 174080 bytes. Total
new storage over the previous two-level filter is 30720 bytes (30 KiB); total
mip storage is 510 KiB for three tracks. Still one texture read per sample,
row/span selection and no per-frame allocation. Source wrap occurs before
compact-level indexing. Palette indices come from the existing ground palette.

Perspective ground filtering now includes the opening scripted flyover. The
affine overhead view remains unchanged. The native RTG odd-edge helper follows
the same selector. Prepared FILTER OFF/STRONG/EXTRA labels are also displayed
during flyovers, with the existing 100-frame notice expiry. HUD, cockpit, sky,
object composition and RTG direct-lock lifetime contracts are unchanged.

Verification: `tools/verify_filter_extra.py` runs actual linked 68030 spans,
three-state controls and notice output; `tools/verify_filter_extra_resolution.py`
uses an independent projection/LOD oracle through 1920x1080 and odd edges.
`tools/benchmark_filter_extra.py` and `tools/read_filter_extra_benchmark.py`
compare preserved/Off/Strong/Extra captures across three tracks, cockpit,
overhead and three scripted flyover poses. `tools/test_filter_extra_native.py`
exercises flyover toggles, driving, sampling and Esc on AGA and direct CGX.
Run emulator tests sequentially. Existing capture files skip completed runs;
move them aside before deliberately starting a new benchmark series.

Package with `tools/package_filter_extra.py`, retaining ObjectUpdate and the
accepted milestone. It creates a complete runtime-only ExtraFilter drawer and
refreshes canonical Latest, backing up the previous Latest first. Validation
and native visual-review reports are required by the packager.

Memory: the lowest tested configuration for this successor is 2 MiB Chip plus
8 MiB Fast on clean AROS, AGA 320x200 and direct CGX 320x256. Both passed live
flyover/driving/sampling/quit tests. This does not establish the absolute minimum
or guarantee a populated Workbench session. Recommend 16 MiB Fast for low modes,
32 MiB for higher RTG. Separate RTG VRAM was 16 MiB in this test; its minimum is
unverified. See `analysis/filter-extra-memory-static.json` for loaded hunk and
runtime allocation accounting, and `analysis/filter-extra-8mb-verification.json`
for evidence. Filter storage grows by only 30 KiB in this revision.

### Reduced flyover backup successor — 11 December 2026

Build both current successors with tools/build_flyover_small.py into
work/flyover-small/prototype. Prepared filter maps, notices and RTG renderer
layout remain those in work/filter-extra. Production outputs are VK-FlySmall-AGA
and VK-FlySmall-RTG. Forced-mode / VK-FS test executables are not deliverables.

The flyover backup retains h24..Chip end, Fast start..h6, h8..Fast end. Do not
write to excluded Chip artwork/audio banks or h6/h7 images during an active
flyover without updating this contract. Asset loading remains before entry;
audio and rendering use separate writable buffers. See
analysis/FLYOVER_BACKUP_REDUCTION.md for lengths, lifecycle and evidence.

The full-memory-copy reference remains in work/filter-extra and the exact
ExtraFilter ZIP. cpu_hunks.load_hunks now optionally accepts slot_sizes for
paired test placement; omitted preserves the previous loader behaviour. Native
comparisons use actual OS allocation independently of that test facility.

Package with tools/package_flyover_small.py after completed CPU/native reports.
It creates the runtime-only RAMUpdate drawer and canonical Latest, preserving
the prior Latest under work/flyover-small and keeping ExtraFilter intact.

### Current-track loading successor — 11 December 2026

Current build entrypoint: tools/build_track_stream.py; outputs VK-TrackStream-AGA,
VK-TrackStream-RTG and the required build/VK-Tracks.dat. Source is isolated in
work/track-stream/prototype, derived from flyover-small; hand-maintained loader
is work/track-stream/track_loader.s. Shared prepared ExtraFilter maps/layout and
all earlier rendering optimisations remain. Do not use older builders/packagers
for Latest. Package with tools/package_track_stream.py after completed reports.

The data file must accompany both runtime payloads. PROGDIR resolution is tested
while launched from RAM: with the executable in a separate drive folder. Six
versioned directory entries preserve track*2 + 1-class resource ordering. Load
only the selected track/mips/AI/route blocks, validate lengths/metadata/checksums,
relocate AI as before and mark ready only after success. Files/library references
close on success and failure. Loading occurs before fresh race/flyover; failure
stays in the main menu with retry instructions. No per-frame loader calls and
no additional full-track buffer. See analysis/TRACK_STREAM_MEMORY.md for format,
exact RAM figures, failure semantics and validation scope.

Lowest tested clean AROS configuration is now 2 MiB Chip + 4 MiB Fast at AGA
320x200 and direct CGX 320x256; RTG test uses 16 MiB separate VRAM. Recommend
headroom for Workbench/driver usage. Do not confuse executable allocation totals
with whole machine usage: dynamic RTG menu/fallback surface and pre-scaled art,
audio, OS/driver and VRAM are additional. Direct RTG still allocates the Fast
surface for menus/fallback; eliminating that is separate work, not part of this
track-loading change. Older RAMUpdate/ExtraFilter packages remain self-contained.

### Final release — 11 December 2026

User designated the current-track-loading AGA/RTG package final. Exact runtime
and prepared development snapshot: milestones/2026-12-11-final. Preserve it
unchanged; any future work is a successor. No further optimisation is queued.
