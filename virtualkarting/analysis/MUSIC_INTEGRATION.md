# Original music through ptplayer 6.4

The supplied executable's hunk 9 contains five concatenated four-channel M.K.
ProTracker modules, totaling 174,980 bytes. It is already embedded byte-for-byte
in the prepared snapshot, so the new build does not duplicate the module bank.
`verify_music_assets.py` validates each complete MOD's bounds, samples, pattern
count and original selection operands:

| Context | Original offset | Title | Bytes |
|---|---:|---|---:|
| Menu 0 | 0x18b34 | champ win 1 | 34,472 |
| Menu 1 | 0x211dc | champwin2 | 39,336 |
| Menu 2 | 0xf88a | mod.presother | 37,546 |
| Qualifying flyover | 0 | qualifying1 | 28,000 |
| Race flyover | 0x6d60 | qualifying2 | 35,626 |

Original main code 0xf1c cycles the menu tunes. 0x5be4/0x5c16 selects qualifying
or race prelude, and 0x5dba chooses the corresponding flyover module. The original
stops music before driving. The native controller preserves that division: music
in menus/flyovers, existing SFX during driving, silence on the native results
panel. Menu music continues across selectors/options and advances when returning
from gameplay. This is not a claim to reproduce every legacy menu fade/restart.

Frank Wille's ptplayer 6.4 is configured with OSCOMPAT=1 and MINIMAL=1. It reserves
four Paula channels through audio.device and registers CIA-B timer callbacks
through cia.resource. It does not replace the OS interrupt vectors. CIA replay
timing is independent of render-frame rate and the AGA Tab display switch.
The only vendor edit removes its final END directive for source inclusion.

A 39,336-byte Chip RAM work buffer holds one complete current module, copied only
when the song changes. Its immutable source is snapshot_h9. Before driving,
ptplayer stops and releases its timers/channels, then the existing audio.device
adapter opens its engine/tyre/opponent/effect streams. The reverse transition
aborts and reaps every effect request before giving the channels to music.
Results/quit stop playback. Quit releases the work buffer and restores the saved
audio-filter bit. Failed allocation/installation leaves the game usable without
music; the player is never removed after a failed installation.

The SFX adapter now supports repeated open/close: pointers and started flags are
cleared after release, pending effects are discarded, and period/volume caches
are invalidated before reopening. This prevents double frees and silent channels
caused by stale cache values. Existing sample sequences and parameters are intact.
There is no music replay work during driving, and no new gameplay frame copy.

Validation executes the real assembled ptplayer, 4,000 CIA ticks for each of all
five modules on both builds, with audited OS-call stubs. Active DMA pointers must
stay within the Chip buffer. Tests enforce exclusive channel ownership, complete
resource cleanup, repeated transitions, double close and failed-install handling.
Separate original SFX checks validate all collision/best-lap/off-track segments.
Existing full race flyover/reset/session and record tests pass on the new binaries.

Native AROS 68030 checks capture all five tunes, two driving intervals, silent
results, returning menus and Esc on both AGA and RTG. AGA switches PAL/NTSC during
music. Waveform checks verify activity in each expected segment, no clipping and
silence after exit. These are structural/audio-output checks, not a human listening
assessment or real-hardware validation. A full driven WinUAE race remains pending.

`music-status.bin` contains eight big-endian longs: last music status (1 success,
-1 failure), starts, stops, played-song bitmask, successful CIA/player installs,
failures, final owner, remaining work-buffer pointer. The five-tune native test
expects `(1,5,5,31,3,0,6,0)`. All previous diagnostics and saved records remain.
