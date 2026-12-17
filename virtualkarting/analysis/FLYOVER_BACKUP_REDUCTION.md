# Reduced flyover backup — AGA and RTG

Successor to the accepted ExtraFilter build. Rendering, assets, filter settings,
input, audio and track-loading code are unchanged. Only the ranges copied into
and out of the flyover backup are changed.

| Loaded allocation | Previous | Reduced backup | Saving |
|---|---:|---:|---:|
| AGA executable, bytes | 8,027,604 | 6,448,956 | 1,578,648 |
| RTG executable, bytes | 7,985,668 | 6,407,020 | 1,578,648 |
| Backup payload, bytes | 2,019,712 | 441,032 | 1,578,680 |

The copy code grows by 32 bytes, giving a net saving of 1.5055 MiB per build
(about 19.7% AGA / 19.8% RTG resident executable memory). The retained backup
is 430.7 KiB. The zero-filled allocation is smaller at LoadSeg/startup and stays
smaller during the flyover: this is not just freeing memory after the flyover.
Download size barely changes because this storage was BSS, not on-disk pixels.

## Retained ranges and invariant

- snapshot_h24 .. snapshot_chip_end: 2,760 bytes, complete original sprite/
  Copper-control area (now used by software composition).
- snapshot_fast .. snapshot_h6: 78,424 bytes, original main/code/state prefix.
- snapshot_h8 .. snapshot_fast_end: 359,848 bytes, conservative state/workspace
  tail including AI/routes, HUD, original scratch storage and other hunks.

Excluded: the Chip-image/audio banks preceding h24 (865,984 bytes) and the Fast
h6/h7 object-image/track bank (712,696 bytes). They are source assets during the
flyover. Track load populates h7 before flyover_begin. Music/SFX playback uses
separate Chip allocations; software rendering and native display write separate
buffers. Preserve this invariant if future code makes these assets mutable.
The retained ranges are broader than observed individual write addresses, to
avoid a fragile byte-by-byte backup tied to one camera path.

## Evidence and scope

- tools/audit_flyover_writes.py: baseline write discovery over all three full
  original scripts plus representative rendered frames. It excludes the old
  bulk restore's writes from discovery. Results are diagnostic, not proof alone.
- tools/verify_flyover_small.py: paired 68030 executions with matched test hunk
  addresses; excluded-range write guards, original scene submission each tick,
  full scripts and early/repeated skips, whole original-state restoration
  comparisons, sampled render comparisons. Test-only padding aligns code
  addresses so pointer-valued state can be compared exactly. Production has
  no padding or additional test API.
- tools/benchmark_flyover_small.py / read_flyover_small_benchmark.py: six native
  AROS runs, old/new AGA 320x200, direct CGX 320x200 and 320x256. All 90 paired
  frame captures, camera records and simulation traces match exactly. Three
  tracks, cockpit/overhead/three flyover poses, both sampling modes.
- tools/test_flyover_small_native.py: native flyover controls, skip, driving,
  1/2 sampling and Esc on 2 MiB Chip + 8 MiB Fast AROS; AGA and direct CGX.

Per-run completion is recorded in flyover-small-verification.json and
flyover-small-native-verification.json. Native P96 and higher-resolution
smoke tests are not newly claimed. Display/render code is unchanged.

Loaded sizes are from the production executable allocation headers, including
BSS and longword padding. OS, stack, allocation headers, driver/video RAM,
audio and dynamic RTG surfaces/artwork are additional and unchanged. This is
not evidence of a new lower minimum machine configuration.

Final result: all 24 paired full-script/skip cases passed, all excluded-range
write guards passed, and both interactive native smoke tests passed.
