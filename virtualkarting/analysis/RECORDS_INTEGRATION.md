# Persistent race records — 5 December 2026

The VK-Records builds continue the native session preview. They add persistent
race lap and five-lap total records for every track and kart class. The original
record layout is retained: six qualifying, six race lap and six race total longs.
Qualifying remains unavailable. First startup uses the original unset value
0x000f0000, removing the unrelated personal best embedded in the captured state.

The native comparison routine is checked against relocated original instructions
0x57f8–0x5a2c for all six combinations, unfinished/finished races and faster/slower
times. It retains the original five-lap gate for total times and additionally
rejects nonpositive inputs. Results, R, M and Esc collect improvements. Flyovers
and menus cannot acquire records from the captured state. TRACK BEST displays the
current track/class race lap record in the results panel.

File access occurs only during startup and normal exit, using the already opened
dos.library. The display loops retain their existing single presentation and no
extra gameplay screen copies. Records are not committed if the emulator/process
is terminated without normal exit.

PROGDIR:vk-records.0 and .1 alternate 88-byte big-endian saves: VKR1 magic,
generation, 18 original record longs, rotate/XOR checksum, reserved zero long.
The loader rejects wrong sizes, magic, checksum, reserved bits, zero generation
and record values outside 1..0xf0000. It selects the highest valid generation.
Writes target the other slot; failures leave the active slot intact and report
a DOS message. Generation wrap is rejected. This protects against partial writes;
the checksum is for accidental corruption, not authentication.

Validation includes assembled-code DOS stubs for 96 malformed-slot cases per
backend, open/short-write/close failure, save/reload and unmodified-save avoidance.
A native AROS fixture uses the same source with controlled results to perform
real DOS writes, select the newer generation, truncate it, and recover the older
slot while running from RAM: and saving beside its executable. Both actual game
binaries pass native selection, driving, restart/menu and Esc. CPU session and
edge checks cover all classes/tracks and equal AGA/RTG rendered results. Package
sources rebuild byte-identically to the tested binaries. Controlled results do
not establish that an autonomous or human driver completed five laps.

Original main/options/qualifying menus, additional input devices and a complete
driven WinUAE race remain outstanding. Earlier release archives are preserved.
