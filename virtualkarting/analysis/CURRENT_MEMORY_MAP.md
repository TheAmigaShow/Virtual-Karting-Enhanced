# Baseline memory map — ExtraFilter, 11 December 2026

Read-only audit. Exact AGA and RTG rebuilds match the delivered binaries byte
for byte. Section totals rounded to hunk longword allocations match executable
headers: AGA 8,027,604 bytes; RTG 7,985,668 bytes. These are resident allocations,
not disk sizes. Map categories are disjoint. Sources: memory-sections-AGA.txt,
memory-sections-RTG.txt, memory-map-groups.json, filter-extra-memory-static.json.

The map is conceptual, not a physical address map. Most sections request ANY
memory, normally Fast with possible Chip spill. AGA explicitly requests 130,240
bytes Chip and 512 Fast; RTG requests 12 Chip and 64,128 Fast. Audio adds 82,060
Chip bytes in both. OS, stack, allocation headers, library and driver memory
are additional. RTG dynamic surface/player/HUD and separate VRAM are shown
separately; screen buffer estimates omit driver alignment and Workbench.

## Opportunities, in proposed order

1. Narrow the flyover restore copy: current workspace 2,020,748 bytes, of which
2,019,712 is an entire copy of the original state/assets. Audit original-script
writes and restore only mutable state, or reconstruct from canonical data.
Potential reduction approaches 1.93 MiB, minus essential saved state. Merely
freeing after flyover will not lower startup peak; the full copy must be avoided.
2. Load track/AI/menu resources on demand from a companion data file. Three
track banks alone occupy 1,832,064 bytes and are copied into the active state's
existing track region. Removing embedded banks could save approximately
1.75 MiB; requires new loading/error handling at track changes, not during frames.
3. Keep only current-track mipmaps: 174,080 rather than 522,240 texture bytes,
saving 348,160 bytes (340 KiB). Avoid loading all mip banks into resident hunks.
Keep every mip level and identical pixels. This can share the resource loader.
4. Make developer capture storage optional in release builds. live_trace_records
is 4000 * 44 = 176,000 bytes (171.875 KiB) because STARTUP_FLYOVER is enabled.
Other profile records may offer smaller savings; maintain a diagnostic build.

These estimates are candidates, not implemented or proven savings. They are
not a guaranteed lower minimum RAM requirement. Save/restore correctness,
all tracks, menus/results, audio and peak allocation must be tested afterward.

Keep the 512 KiB translated ground texture initially: it removes palette work
from sampling. Likewise retain direct RTG buffers and prepared player artwork
until larger avoidable copies are addressed. The new filter levels add only
30 KiB; dropping them is not a useful first tradeoff after visual acceptance.
The original active state includes code/assets as well as mutable state, so
its 1.93 MiB should not be described as pure logic or assumed safely removable.

Superseded by FLYOVER_BACKUP_REDUCTION.md. The original illustration is retained
as memory-map-before-flyover.png; current-memory-map.png shows the successor.
