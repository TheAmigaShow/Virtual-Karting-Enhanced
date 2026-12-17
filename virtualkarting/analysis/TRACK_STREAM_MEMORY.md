# Current-track loading — AGA and RTG

Successor to RAMUpdate. Current game logic, rendering, audio, filter strengths,
prepared maps and reduced flyover backup are retained. Track/class data now
comes from a shared versioned VK-Tracks.dat beside the game payloads.

| Resident executable allocation | RAMUpdate | Current-track loader | Saved |
|---|---:|---:|---:|
| AGA | 6,448,956 B (6.15 MiB) | 4,006,132 B (3.82 MiB) | 2,442,824 B |
| RTG | 6,407,020 B (6.11 MiB) | 3,964,196 B (3.78 MiB) | 2,442,824 B |

Net saving is 2.32966 MiB per build, measured from actual production hunk
allocation headers including BSS and longword padding. Embedded track/AI/route
banks removed: 2,095,658 payload bytes; inactive mip textures removed: 348,160
bytes. Metadata, old tables/alignment and loader code account for the difference.
Only the active 174,080-byte (170 KiB) four-level mip set remains resident.
The original active track/AI/route regions are reused directly; no second full
track staging allocation, temporary decompression buffer or open handle is kept.

OS/stack/library/driver memory, audio and dynamic RTG allocations are additional.
The companion file is 2,618,222 bytes on disk, shared by both games. It should
remain on the game drive; a RAM disk would consume additional system RAM.

## Lifecycle and data format

On selecting Race or Qualify, before fresh-race setup and the opening flyover:
open PROGDIR:VK-Tracks.dat, verify actual length, header and selected directory
entry, then read/check the four selected blocks directly into snapshot_h7,
mip_buffer, snapshot_h8 and snapshot_h18+16. Apply exactly the old five AI
pointer relocations and class flag. Rebuild the existing palette-translated
texture cache as before. Only after successful loading can gameplay begin.
Restarting the current session needs no reread. No new disk I/O in render/tick.

File: 16-byte big-endian header (VKTD, version 1, six entries, total length),
then six 48-byte entries indexed track*2 + 1-class, preserving original class
resource ordering. Each entry has four offset/length/checksum triples for
track, mipmaps, AI and route. Track/mipmap blocks are shared between classes.
Offsets are longword-aligned. Rotate-left/XOR checksum covers BE longwords then
remaining bytes. The exact compiled header/selected directory must match the
file, so an incompatible release or corrupted metadata is rejected before
payload writes. Checksums verify payload integrity, not cryptographic security.

Each attempt closes its file and library reference. Failure clears ready state
and stays in the menu with a readable error. In-place payloads can be partially
overwritten on failure; they are never rendered as a race. A complete successful
retry replaces all selected data before enabling gameplay. No old-state rollback
buffer is needed. Build and package the data and both executables as a set.

## Validation

- Actual linked 68030 loaders: eight track/class/repeated-switch sequences per
  backend. Every loaded geometry, mip, relocated AI and route byte matches the
  prior prepared assets. Exactly the selected four payload blocks are read.
- Twelve failure/retry cases per backend: missing file, truncation, bad header,
  bad selected directory, corruption in each of four blocks, short read, seek
  failure, close failure and library-open failure. No failed load enters a race;
  file handles close and valid retries succeed. Mipmap destination guard passes.
- Six native AROS comparison runs: before/after AGA 320x200 and direct CGX
  320x200/256. Both classes, all tracks, 1x1/2x2, cockpit, overhead and three
  flyover poses: all 180 frame pairs, camera records and gameplay traces match.
- Native AGA and CGX 320x256 driving, flyover controls, sampling and Esc passed
  on 2 MiB Chip + 4 MiB Fast, no RAMSEY/Z3 system RAM. Logs confirm 4 MiB Z2
  Fast; separate RTG VRAM remains 16 MiB. Captures reviewed. This is the lowest
  tested clean-AROS setup, not an exhaustive minimum or Workbench-load guarantee.
- Native AGA missing-data message observed; restoring the file and retrying
  entered flyover/gameplay and quit cleanly. Native P96/full normal requester
  path and high-resolution low-RAM configurations are not newly claimed.

Tools/evidence: build_track_stream.py, verify_track_stream.py,
benchmark_track_stream.py/read_track_stream_benchmark.py,
test_track_stream_native.py, test_track_stream_retry.py; corresponding
analysis/track-stream-*.json and native screenshot/log folders.

## Why direct RTG still has similar system RAM use

These executable totals are dominated by shared game state and artwork. AGA's
125 KiB planar pair is included in its static allocation. RTG's actual display
buffers occupy separate VRAM. Direct drawing avoids a per-frame Fast-to-VRAM
upload, but rtgv_surface_open still unconditionally reserves the Fast RAM menu/
fallback surface: 64,000 bytes at 320x200, 81,920 at 320x256, 2,073,600 at 1080p.
These dynamic allocations are OUTSIDE the table; higher-mode player/HUD caches
are additional too. This step does not change that display contract. Deferring
or reusing the fallback/menu surface is a separate future memory optimisation.
