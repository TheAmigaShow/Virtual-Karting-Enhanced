# Virtual Karting II • 16 December 2026

> These notes cover a local development tree. Original files, runtime packages,
> test captures and historical milestones are excluded from the public source.
> See [Building locally](../BUILDING.md) for assembly requirements.

First inspection of the supplied VirtualKarting2AGACD.zip. ZIP CRC passed.
VK2 is a 26-hunk Amiga executable. Main hunk 0 starts at file offset 0x84.
Extracted raw sections h0 etc. Original files are in original/VirtualKarting2AGACD.
The first game's files were read only.

decode.py uses the VK1 original depacker under Unicorn. All six Track files
decode to 615828 bytes. The first 524288 bytes give a 512 by 1024 texture.
Disk 1 ground bytes differ from VK1 at 22821, 0, 9072 positions respectively.
All six disk 1 O files match the corresponding VK1 AI banks exactly.
FS0 through FS2 on disk 1 are exact subsequences of VK1 hunk 17.
VK2 h5 equals VK1 h5 (player poses). VK2 h10 equals VK1 h9 (module bank).
VK2 h6 is 150496 bytes versus 101988 in VK1. Graphics layout still needs tracing.

Hunk 0 + 0x13ec6 references hunk 12, the 4096-byte MP allocation.
0x13f04 selects one of 16 offset lists at 0x14006, each 25 or 26 cells before
the sentinel (15,15). Cell address is 32*(8*y+x) with x 0..7, y 0..15.
0x13f84 processes up to four 8-byte records per cell, stopping at the first
nonpositive type. The remaining words are local X, Y and angle. Camera-relative
rotation emits four longs per candidate. maps.py plots these origins on the
decoded ground using the VK1 reference palette. The colour mapping and inferred
cell-centre alignment are diagnostic. No emulator capture yet.

In disk/track order there are 230, 414, 288, 282, 275 and 380 reachable entries.
Enumerating all grid centres and heading lists yields maximum candidate counts
64, 96, 93, 86, 82 and 92. These are upper bounds before subsequent culling.
Determine downstream clipping, orientation, image selection, drawing order and
visible counts with karts before choosing the enhanced renderer's object limit.

## First scenery replay

scenery.py runs the supplied VK2 hunk 0 routine at +0x116ce on a Unicorn
68030. It loads the corresponding MP bank into hunk 12, enables scenery,
disables opponents and seeds a 256-byte pitch chunky surface with index 170.
+0x11700 marks the end of collection. +0x11716 consumes candidates in list
order. The normal near threshold is 80 world units, increasing to 272 when
the long at +0xc08c reaches 10000. +0x14e18 dispatches the projected types.
+0x15a4e takes a part descriptor and +0x15be4 follows successful clipping.
The reference uses software scaling and colour keying. Preserve the 68k
swapped halves and delayed ADDX carry for parity. A mirrored sample can
cross a frame boundary by one byte. The diagnostic captures both neighbours
from emulated memory. Use explicit padding in native code.

check.py compares the complete 160 by 100 scenery surface, including untouched
pixels, across 16 synthetic camera positions/headings per track. See checks.csv.
96 views, 4250 candidates, 3921 depth passes, 5071 parts submitted, 3341
parts through clipping, zero differing pixels. Tests exclude opponents, ground,
sky, gameplay timing and display conversion. Positions may be off road.
The VK1 bridge limit of 32 parts is too small even after clipping.

frame.py uses the first game's projection with VK2 h16 and the decoded ground.
The VK2 sky code at +0xffba matches VK1's unrolled sampling sequence.
The comparison uses track 1 of disk 1, camera (38,680), heading 0, height 7000.
42 candidates become 40 projected objects, 69 parts and 50 clipped-in draws.
Both images use the VK1 diagnostic palette and doubled sky columns. The
320 by 200 version doubles projected rectangles and resamples the source
art and ground. This is a host reconstruction, not a native build or a
capture of the original display pattern. Next add rivals and check occlusion.

From virtualkarting2 run ../virtualkarting/.venv/bin/python check.py and
../virtualkarting/.venv/bin/python frame.py, then python show.py with Pillow.
Requires the existing sibling VK1 tools, sky curve and palette.

## Opponent replay and overlap checks

rivals.py relocates five offsets in each 40-byte O bank header into hunk 8.
Hunk 17 +0x112 checks stream lengths and +0x216 reads an absolute starting
pose, then signed 5/5/6-bit delta records with two auxiliary bytes. The
original decoder handles heading smoothing and stream restart. Five 64-byte
records at main +0x1479a feed +0x146e6. Type 11 uses the heading table at
+0x15914 and horizontal mirroring. The tested path appends drivers in slot
order after scenery. No depth sort was added. Adjacent offsets can coincide.

Run ../virtualkarting/.venv/bin/python verify_pack.py from virtualkarting2.
Across six tracks, H and L banks and eight ticks per bank, 96 complete 160 by
100 object buffers matched under Unicorn. 93 views had overlapping karts,
93 had kart and scenery overlap. Reversing kart draw order changed 32675
pixels across 93 views. The oracle shares original game projection and
replay with the reconstruction and independently tests the compositor only.

sh movie.sh builds a six second diagnostic from disk 1 track 1 H. Drivers
are separated by four recorded steps per slot. The synthetic camera follows
the fifth driver and varies its lateral position and distance. 150 frames
were rendered offline at 320 by 200, displayed at 3x nearest neighbour.
25 fps is playback speed. Timing, grid, palette, player, HUD, audio and
native display remain unverified. Next trace VK2 player and HUD sprite DMA.

## VK2 cockpit and race HUD replay

The original input update at main +0xf48c reads h21 +0x70b through +0x70e.
Throttle +0xd038 and active brake +0xd040 select the five poses at +0x111c8.
Steering +0xd070 is independent. h5 is identical to VK1. The first 71248
bytes of h4 match. HUD selection runs +0xc972 to +0xcabe and +0xceb6 to RTS.
Hunk 22 +0xc30 holds the sprite heads. Read split pointers from h25 +0x44.
Cockpit position, control and pointers are in h25 +0x11bc, +0x11d4, +0x1224.
Clamp rows to the spacing of the paired pointers. At height 28000 with
horizon 5 the Copper implies 15 rows where there are only 14 per plane pair.

From virtualkarting2 run ../virtualkarting/.venv/bin/python check_overlay.py
and sh cockpit.sh. Requires VK1 build HUD and cockpit compositor hunks, LUTs,
integration palette and tools/race_frame_bridge.py. The VK1 modules run
in emulated 68030 memory on VK2 sprite data. The separate bit decoder
uses the same pointers and LUTs. It checks both composition stages and guard
bytes across 90 cases and 150 preview frames. This validates composition,
not exact VK2 palette, hardware DMA, full game state or Amiga performance.

Preview uses two scripted control updates per frame. All five poses and
both steering limits were reached. Speed uses driver five's +0x10 field /73
as a proxy. RPM is illustrative, gear five and sixth place fixed, timers
scripted. The prior camera and pack path remain independent of controls.
Next connect actual physics, race state and controls to this scene.

## Player integration and race state

physics.py runs VK2 main +7338 defaults, +b43c GRP player initialisation
and +66ae opponent setup through +6746, with relocated O bank offsets.
Selected 7000 camera, automatic gears, sixth position and 2999 remaining
ticks. The harness seeds the session directly. It does not run menus,
qualifying, interrupts, game exit, sound or physical controller polling.
The custom register page is scratch RAM. The h17 +112 replay runs once
per tick. Main +c67a through +cabe handles clock, surface, finish line and
HUD. The digital input update at +f48c precedes +cae2 through +ce3c
(gears, dynamics, audio register writes and opponent interaction).
+c0a8 yields the camera. Render with its actual pitch and the original
driver slots. Overlay.paint reads the same emulated state without reseeding
the dashboard. Projection still uses the integer angle for the scenery
bridge. Palette and viewport are provisional. VK1 files remain read-only.

Run sh player.sh in virtualkarting2 to create the offline movie. The
320 input ticks in driving.py are deterministic. Output every other tick
at 25 fps. This is a playback convention, not measured Amiga performance.
From the same directory use ../virtualkarting/.venv/bin/python with
verify_player.py, check_race.py, check_overlay.py and check.py.
The 64-tick tests sample both banks on six tracks. A repeated 320-tick
drive gives the same final state. On Track1 H, acceleration/coast/brake
yield 95/79/15 km/h. check_race.py injects driver positions at a safe
lateral gap, giving 6,5,4,5,6. Two seeded crossings at texture column 45
reject insufficient distance and accept valid distance with a time award.
These fixtures do not establish full lap or race completion. Race HUD
selection precedes the opponent interaction by one tick in this harness.

Next port the validated tick sequence and object capture to the native
68030 harness, then test a playable single-track AGA and RTG build.

## Playable preview 01 • AGA and RTG

sh make.sh and python tools/icons.py build from the original local data
plus the unchanged sibling VK1 tools, renderer and Kalms converter.
native_gen.py discovers relocations by comparing two initial load addresses,
redirects legacy custom-chip references, splits the simulation at +cabe and
+ce3c and captures 84-byte draw states from +15a4e. 256 part slots. Reuse
VK1 scene, HUD, PAL/NTSC AGA, private indexed RTG and device input code.
The VK2 scaler uses swapped accumulator halves and ADDX in both modes.
Restart retains 0x61000 bytes of mutable ranges. Timer device target 50 Hz,
eight-tick cap. No music, SFX, menus, results or variable displays yet.

native_test.py exercises both actual executable hunks via Unicorn. It checks
320 input ticks against the harness, six 1x1 and six 2x2 frames per binary
against the pixel oracle, Esc flag, timeout and reset. Re-run with the
VK1 venv. wbsmoke.py runs the icon.library and WBStartup test harness
in isolated FS-UAE / AROS. Stage 3 means the shell run completed and a
fresh process replied to the Workbench launch message on exit. The first
AGA icon lacked selected-image flags. Rebuilt both icons with two images,
retaining VK2's original NewIcons first state. Both final reports stage 3.
Physical joystick, real hardware and Windows WinUAE remain unverified.
See analysis/preview-01.sha256 for the exact packaged files.

## Preview 02 • Race audio and optional music

Preview 01 retained. VK2 h10 matches the five VK1 modules. VK2 h11
differs in 6270 sample bytes. The original h9 player is called at +1124
and +6880. Flyover teardown at +6acc calls h9 +126 to silence Paula.
Driving code at +7362 assigns three loops on 0, 1 and 3. Impacts, lap
and hazard sequences use channel 2. Patches at +ceaa, +c83a and +d6d6
forward the original tables to audio.device. Contact is edge triggered.
Music is an optional preview control, separate from race sounds. M cycles
the five MODs then returns to effects. S selects effects or toggles mute.
ptplayer 6.4 OSCOMPAT MINIMAL mode, no simultaneous music and effects.
The full ptplayer supports automatic one-shots, but loops reserve channels.

sh make.sh generates both executables. native_test.py still matches the
six frame pairs and the 320-tick run. test_requests.py AGA and RTG check
the 42724-byte sample copy, engine period changes, individual segment
parameters for the 4/48/1 effect sequences and cleanup using Exec stubs.
sound_test.py AGA RTG captured OpenAL WAVs from AROS under FS-UAE.
check_capture.py checks the captured builds by hash, active sound windows,
mute, silence on exit, and peaks below full scale. Both returned to DOS.
The capture is a smoke test, not a listening test of every effect or
a Windows WinUAE result. Preview 02 retains the single-track scope.

## 16 December 2026 — Preview 03, six circuits

F1 to F6 map to Track0 through Track2 on disks 1 then 2. F2 remains
the original Preview 02 start. The input handler queues a request.
The rendering task runs the original unpacker at h22+$117e into the
single 615828-byte terrain slot. The address stays fixed, so explicitly
invalidate low_texture_source. Load the MP map, relocate the five H bank
offsets and restore the matching GRP before player and opponent setup.
Restart reuses the unpacked circuit. Discard elapsed loading time before
the first tick. Audio implementation unchanged.

Build with sh make.sh. Run track_test.py using the VK1 venv. It switches
1 through 6 and back to 2 via raw keys in both executables. Decoded
terrain and MP match the files. Selected game fields match the reference
for 48 accelerating ticks per visit. Both render modes match the complete
reference frame at tick 48. Restart checks player coordinates. Run
circuit_sheet.py with system Python to reproduce the selection guide.
native_test.py and test_requests.py passed for both builds. See
preview03-tests.log. No full-race or championship validation.
AROS / FS-UAE track_smoke.py AGA RTG showed all six circuits in order
on each backend, R on F6 and Esc returning to DOS on both.

## 16 December 2026 — Preview 04, filtered ground and smoother engine

Preview 03 retained. sh make.sh now uses python3 with numpy to build four
palette-quantised levels from each VK2 terrain. mip_gen.py takes the final
VK1 track-stream 68030 spans and selector, enabled only in the ground code.
The 1x1 path shares the pretranslated texture with 2x2. F8/G cycle Extra
(default), Off, Strong. Only the selected circuit expands into a 174080-byte
buffer. Packed levels for all six tracks occupy 569671 bytes in the executable.
No additional work per frame to build levels. Sky, objects, HUD and cockpit
remain on the original passes.

A quarter of the remaining engine period difference is applied on every
physics tick in Q8. Only audio.device channel 0 reads this output. Physics
and the original shadow remain unchanged. On slow machines multiple physics
ticks can still share one audio update. pitch_test.py compares the assembled
requests with Preview 03 over 650 ticks. Peak change across the complete run
32 to 21, over ticks 436 to 504 during acceleration 27 to 5. Volume commands
match. test_requests.py passed on both builds. sound_test.py AGA RTG and
check_capture.py verified sound, mute and shutdown under AROS with FS-UAE.

track_test.py checks all six tracks plus return to F2. It compares 1x1 and
2x2 for all three filter states against frame.py, verifies all mip bytes,
keypress debounce and notices. native_test.py checks the unfiltered frames
against the previous reference. Tested with VK1 venv. filter_sheet.py
generates a close-up comparison from F3 tick 48 using the system Python.
filter_smoke.py confirmed Off, Strong and Extra on both AROS displays, including changing to F3 in 2x2 and exiting to DOS.

## 16 December 2026 — Preview 05, menus and race results

Original h13 holds the publisher, title and main screens, each 65024 bytes
with 8 sequential bitplanes and a 256-entry colour table. menu_decode.py
unpacks SOP, SKP and both STP pages. art.py and menu_gen.py prepare chunky
pixels and Copper / LoadRGB32 tables. Options keeps the original heading
and offers controls available here. Results use the VK1 status font on
a frozen VK2 frame. Neither screen claims original pixel parity.

native/menus.s owns input and transitions. Backspace is the menu key so
M remains music. Esc exits globally. 125cc and 80cc use H and L banks.
h17+560 and +578 hold qualifying times and slots. A table preserves 12
time/slot pairs across engine resets for the life of the process. The
original $50b2 compares lap times against GRP. $5a68 through $5e34 puts
rivals on the corresponding grid. $c640 restores the race clock ($7938)
and skips the rival tick in solo qualifying. End flags $7957/$7950 select
timeout or finish. Automatic only. No settings or records written to disk.

After sh make.sh, run menu_test.py, native_test.py, track_test.py and
pitch_test.py / test_requests.py per backend in the VK1 venv. See
05tests.log. All 12 track/class pairs on both backends passed menu and
grid checks with injected qualifying lap, timeout and finish states.
This does not cover driving five complete laps. menu_sheet.py compares
indexed AGA/RTG examples and assembles the preview. menu_smoke.py uses
AROS and FS-UAE with real keyboard events on an isolated X display.
Both AROS runs showed startup, main, solo qualifying and results, both track pages, kart selection, 80cc race, options and return to DOS.

## 16 December 2026 — Preview 06, scripted flights, records and RTG

Preserved Preview 05. Build with sh make.sh. Each FS byte drives the
original $c1ca camera tick at 50 Hz from $700a, projected through $70ce.
Stop at the supplied length before any out-of-range command. The original
descent reaches zero, collapsing the textured ground. For projection only,
clamp altitude to 7000 (cockpit height), leaving the next tick unchanged.
Return, Space or fire skips. R and F keys bypass. Reuse the normal reset
path to restore all race data, with no second flyover-state backup.
flight_test.py exercises all commands and samples rendering in both modes.
After natural completion or early termination, the first racing frame
matches a fresh start. Music slots 3 and 4 cover qualifying and race intros.

save_gen.py adapts VK1's two-slot loader to PROGDIR:VK2-Profile.0 and .1.
88 bytes big endian. Magic VK2S, version 1, generation, track, kart,
pixel mode, filter, race audio, 12 times indexed by track*2 + high class,
rotate-XOR checksum, reserved 0. Both builds save on normal exit only.
Qualifying grids are session-only. save_test.py exercises actual assembly
with DOS stubs including damaged, short and long records. AROS wrote the
first slot on each build and reloaded F4, 2x2, filter off on RTG restart.
A subsequent change to Strong wrote generation 2 in the other slot.

viewport_gen.py reuses the VK1 final track-stream RTG sources, compiled
filter-extra layout and odd-edge code. VK2 h16 trig, h5 pose atlas,
$116c0/4 pose controls, up to 256 object states, sky even rows cached
at track load. Preserve 320x200; larger modes render into Fast RAM and
use WriteChunkyPixels. No direct VRAM path in this preview. Results use
the legacy final frame and its overlay as 4:3 art. ASL v38 requester
with 320x200 automatic fallback on minimal ROMs without ASL. No forced
modes in the archive. requester_test.py used library stubs, including
cancellation and invalid modes. The actual requester needs AmigaOS testing.
viewport_test.py used assembled code and guarded allocations up to 1080p,
including 641x481. No high-resolution speed claims. testhi.sh produces
a separate 640x480 AROS test executable. smoke06.py HI AGA RTG checked
flyover, skip, driving, pixel mode, filter, circuit switch and clean exit.
Original Preview 05 renderer, menu and audio tests also passed.

## Preview 07 • 17 December 2026

RTG performance and mode selection. AGA matches the archived 06 executable
byte for byte. Changes are local to VK2. After viewport_gen.py, make.sh
runs rtg_tune.py on regenerated assembly. Never patch the VK1 milestone.

The renderer clears previous_panorama at the start of every perspective
pass. Heading, curve table, palette translation and step are fixed for
that pass. At widths divisible by 16, repeated source addresses reuse
the first sampled line in the Fast RAM surface before drawing objects.
No extra row allocation. Odd and other widths keep the old sampler.
BFEXTS extracts the signed integer half of the texture coordinate on the
68030 in the base and mip ground loops. It preserves fixed-point wrap.

The common OS 3.1 presentation path still uploads indexed pixels with
WriteChunkyPixels. No VRAM locks. ASL and automatic fallback now share
the same availability, depth, dimensions and RTG checks. Unfamiliar
unflagged IDs can be confirmed by p96GetModeIDAttr(P96IDA_ISP96) or
IsCyberModeID. The optional libraries close at the end of mode selection.
Removed the obsolete enumeration dump. The AROS 68k ASL 50.11 tested here
passed the requester pointer in A1. Only when version and pointer match
does the callback try the observed D3 ID. An ordinary A1 ID follows the
normal route. The selected ID is always independently validated.
Future AROS builds may need retesting because D3 is undocumented.

Tested full AROS with uaegfx and ASL, cancellation, selecting 1280 x 720,
flyover, driving, 2x2, filter, F4, profile creation and Esc back to shell.
Also ran the minimal AROS RTG fallback and AGA smoke tests. Both returned.
requester_test.py exercises driver calls with stubs, including absent,
mixed and rejected modes. Native AmigaOS Picasso96 and CyberGraphX driver
installations remain unverified. Save, track, native, flyover, pitch and
audio request tests passed. compare07.py compared guarded assembled frames
against build/VK2-Preview-06/VK2-RTG. All 35 SHA-256 values matched.

bench07/Results.md documents the paired runs. Use bench07/summary.py for
the pooled medians. Discard exploratory timings taken during concurrent
emulation. The instrumented builds use the same renderer spans as release.
Legacy 320 x 200 bypasses scene probes so only its total is meaningful.
At 1280 x 720 driving, 1x1 went from 139.90 to 94.24 ms and 2x2 from
66.19 to 54.14 ms. Host noise is visible in the control. No direct
inference to hardware 030 timings or complete frame rates.

## Preview 08 • 17 December 2026

AGA direct 2x2, ground and sky. Preview 07 still expanded 160x100 to
320x200 and did full C2P. VK2 does not define VK1's NATIVE_SESSION.
The new aga_display.s gates the fixed Kalms converter on racing phase,
resolution_active and the engine end flag. Live play draws the HUD and
three cockpit pairs in planes. Flyovers omit them. native/filter.s queues
a planar label for the current frame. Results use the expanded last frame
with the full chunky HUD and filter so the panel has a valid background.
Keep native/filter.s as source. It is not regenerated by mip_gen.py.

make.sh enables AGA_DIRECT_LOW, VK2_LOW_BFEXT and VK2_SKY_PAIR only for AGA.
aga_tune.py generates AGA-specific assembly from the shared routines.
The 16000-byte buffer is longword aligned. 2x2 ground uses signed BFEXTS
for all mip levels. Sky row d6 starts at an even index and walks upwards,
so an odd d6 can copy the already sampled row at +320 before objects.
RTG unchanged. Two successive builds matched the live-tested release.

aga_compare.py checks assembled 07 and 08 bitplanes with guards. 136 pairs
identical. display_test08.py decodes the new AGA planes for existing native
and track tests. Tests passed for all circuits, flyovers, menus, saves,
input, sound, pitch and requester. FS-UAE smoke06.py AGA and smoke08.py
covered an existing profile and clean launch, both sizes, F4, G, Tab,
menu and Esc with profile write and return to shell.

bench08/run.py instruments both paths in one executable. See Results.md
and run1 through run3. At the two driving poses median paint plus C2P
fell by 48.5% and 52.5% in 2x2. Direct conversion produced most of the
gain. 1x1 savings were smaller at 3.5% and 6.1%. No physical 030 or
WinUAE measurements. Chip RAM contention may change the overlay cost.

## Preview 09 • Sprite depth and AGA presentation

VK2 builds the scenery list at +13eb6, appends rivals at +146e6 and
projects sequentially at +11716. Capture the signed depth from the
previous record's last long via +1179c. Insert visible parts into a
stable descending table of address/depth pairs (2048 bytes). Equal
depth preserves multipart order. Both sizes and RTG native viewports
iterate the same list. Collision and simulation are unchanged.

depth_test.py reproduces circuit 1, 57 throttle ticks, pixel (220,122).
Both modes match independent sorted reference frames. Track checks
cover six courses, both sample sizes and three filter levels.

AGA checks the beam after WaitTOF, committing during lines 8 to 22
with interrupts masked for the pointer update. A Copper WAIT stops
the display at black for palette changes while the next list is built.
RTG already hides palette changes around WriteChunkyPixels. Its 320x200
shortcut and other viewport paths were tested separately. AROS smoke
runs reached the menu, race and shell on both builds. The intermittent
WinUAE breakup remains unconfirmed. No hardware timing measurements.

## Preview 10 • Independent 50 Hz race audio

The shared 68030 producer in native/bridge.s publishes after pitch_tick.
native/sfx_task.s owns an Exec task (priority 5, 8192-byte stack) and
its own timer.device UNIT_MICROHZ port. Each deadline advances 20 ms.
It subtracts service time and resynchronises on a missed deadline.
PAL, NTSC and RTG presentation have no role in scheduling.

Each 16-byte entry carries three period/volume pairs and the original
effect sequence address. Forbid/Permit protects the eight-slot queue.
Use actual intermediate physics states, including existing Q8 smoothing,
to avoid inventing intermediate pitch values. Empty holds the last DMA
loop settings. Overflow discards the oldest entry. Effects on different
ticks survive catch-up, while the last trigger within a tick wins and
new effects still replace channel 2 playback. Music stays exclusive.

Only the audio owner opens, updates and closes audio.device. The game
waits for shutdown before switching to PTPlayer, restoring engine data
or unloading. Timer/task startup failure falls back to frame updates.
A simulation freeze still stops new audio states, with catch-up limited
to eight ticks by live_clock.s.

### Reproduction and measurements

Run sfx_test.py AGA and RTG separately for assembled producer/consumer,
counter wrap, overload, events and signal failure. test_requests.py
checks the original samples, request parameters and teardown.
Native, depth, track, viewport, requester, menu, save, pitch and flight
checks passed. Clean assembly from source plus prepared inputs matched
both executable hashes.

Under FS-UAE/AROS, run sh audio_stall10.sh followed by
PREFIX=Stall DIR=Stall10 python3 audio_smoke10.py AGA RTG.
Only this instrumented build waits four refreshes before each race paint.
The two right columns count work within those intentional waits.

| Build | Pauses | Snapshots consumed during pauses | Period/volume commands during pauses |
| --- | ---: | ---: | ---: |
| AGA | 147 | 576 | 295 |
| RTG | 141 | 552 | 296 |

No fallback or ring overflow on either instrumented run. The entire
runs consumed 720 of 723 AGA and 712 of 717 RTG snapshots. Pending
updates are discarded at ownership changes. Counts are observations
from scripted drives and depend on timing. No hardware or WinUAE tests.

## Final • Chrome title

The final AGA and RTG executables use the VK1 chrome lettering below
the II at (134, 176), sized to 120 × 12 pixels. Both title screens
retain the original palette and creator credit. Each executable differs
from Preview 10 only at 1,309 title pixels. The reference hashes identify
the final executables. The earlier build remains preserved locally.
