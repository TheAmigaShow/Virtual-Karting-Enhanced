# Persistent preferences — VK-Settings

The two backends now save track, class, view, transmission and pixel size at
normal Esc exit, then restore them after session initialization on startup.
`prototype/session_settings.s` is enabled by `PERSIST_SETTINGS`; the accepted
renderer remains unchanged. There are no preference file operations in the
frame loop. The new options help describes pixel-size keys and saving, and R
resets all five preferences. PAL/NTSC and the main-menu cursor are not persisted.

## Storage contract

Paths are `PROGDIR:vk-settings.0` and `PROGDIR:vk-settings.1`, independent of
the launch directory and record files. Both backends share the format. Each
file is exactly 40 bytes, big endian:

| Offset | Longword |
|---|---|
| 0 | Magic `VKST` |
| 4 | Version 1 |
| 8 | Nonzero unsigned generation |
| 12 | Track 0–2 |
| 16 | Class 0=100cc, 1=125cc |
| 20 | View 0=3D, 1=2D |
| 24 | Transmission 0=automatic, 1=manual |
| 28 | Resolution 0=1x1, 1=2x2 |
| 32 | Checksum of first eight longwords |
| 36 | Reserved, must be zero |

Checksum starts at `0x9e3779b9`, rotates left five bits then XORs each longword.
The loader reads up to 41 bytes and accepts exactly 40, validates every field
before applying any of them, and chooses the greatest valid generation. Equal
generations retain the first slot. Missing or entirely invalid files leave the
defaults: track 1, 125cc, 3D, automatic, 1x1. No generation wrap is permitted.

Save compares all five fields with the last committed snapshot. Unchanged
preferences do not create or rewrite files, including on a fresh default run.
Changed preferences are written to the other slot. Only a full write and
successful Close update the in-memory generation/snapshot. A failed write
prints a DOS message and leaves the previous slot intact. This protects the
previous complete save against a torn new slot; it is not a filesystem or
power-loss transaction guarantee. Reset retains the prior snapshot/generation
so the defaults overwrite an old selection on the next successful Esc exit.

## Verification

`tools/verify_settings.py` runs actual assembled routines with an independent
Python encoder and injected DOS faults. It covers all 48 combinations, 23
invalid file cases, missing files, atomic fallback, slot alternation, unchanged
saves, open/read/short-write/close failures, generation exhaustion, invalid
in-memory fields, the actual options R handler, record-table isolation and
register preservation. Report: `settings-verification.json`.

`tools/verify_scene_builds.py {AGA|RTG} VK-Settings` checks full gameplay images
against the established display baselines, all tracks/classes/views, 1x1/2x2,
animated driving, flyover/skip, timeout and qualifying results. Menu artwork
is retained; options help intentionally changes. Record and menu/qualifying
tests also accept VK-Settings through `VK_BUILD_PREFIX` / `VK_REPORT_PREFIX`.

`tools/test_native_settings.py {AGA|RTG}` exercises real AROS DOS, startup,
menu selection, settings save and relaunch, fallback from a deliberately
truncated newer slot, restored 2x2 gameplay, unchanged-save avoidance, options
reset and normal OS return. It launches from RAM: with files in a DH0: test
subfolder to verify PROGDIR handling. Screenshots/raw files are retained in
`analysis/settings-native/`; final per-backend results identify binary hashes.

Build with `python3 tools/build_performance.py VK-Settings`; packaging verifies
byte-identical rebuilds from the included source and preserves the baseline.
