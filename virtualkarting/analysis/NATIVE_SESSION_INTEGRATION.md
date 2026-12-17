# Native session integration — 5 December 2026

The new VK-Session builds enter the original kart and track selection artwork,
load all three tracks and both classes, run the original selected-track flyover,
and initialize a new race. This is a development preview, not a complete port
of every original menu or mode. It opens at kart selection; the original main
menu, qualifying/options and persistent records are not exposed.

## State and assets

`fresh_race.s` calls the original counter/countdown, position HUD, opponent and
player resets through private continuation storage. Original hardware/display
setup is excluded. HUD source pointers are refreshed after every game update,
including empty lists and countdown/lap/finish changes.

`prepare_session_assets.py` recovers the original assets, including the texture
wrap regions, scenery/sky, five opponent streams and class-specific recorded
route data. The four recovered menu images are byte-checked against the original
packed executable; the two selectors are converted losslessly from planar to
chunky. Menu palettes change only at phase transitions. Static menu pixels are
copied only when selection changes, never every frame.

The original perspective flyover uses each track's own control stream, hides
opponents and the gameplay HUD, and hands off to a fresh race. Enter skips it by
using the same restoration/reset path. R resets the current race; M returns to
kart selection; Esc quits. AGA Tab PAL/NTSC and the RTG private 320x200 screen
remain in place. Raw keys are consumed after updating game controls.

## Race lifecycle

The original 150-tick countdown, lap/checkpoint logic, time allowance, collision,
opponent and finish-delay code run at the existing fixed 50 Hz. Original race
end flags stop simulation and display a new, simple results overlay with
position, laps, race time and best lap. R/Enter restart and M returns to selection.
The overlay does not replace the original gameplay renderer or HUD artwork.

CPU checks cover all six combinations, complete natural flyovers for each track,
skipping, restarting, timeouts and equal AGA/RTG pixels. Controlled original-code
branch tests cover stopped/paused engine, best-lap sound and fifth-lap finish.
These branch tests do not claim an autonomous driver completed a five-lap race.
User WinUAE testing of a complete driven race remains valuable.

## Audio

`native_audio.s` allocates Paula channels through audio.device with NOWAIT. It
copies the original 42,724 sample bytes once into Chip RAM. Three asynchronous
looping requests carry player engine, nearby opponents and tyre sound. Their
period and volume come from the original game's shadow register writes. Changes
are sent only when values change. Original collision, best-lap and off-track
sample sequences are queued with their original per-segment length/period/volume.
All effect requests are queued ahead, independently of render frame rate.

Menu/results transitions silence playback. Quit aborts and reaps requests before
closing the device and freeing sample memory. Allocation failure leaves the game
usable without sound and is recorded in session-status.bin. Audio device request
validation and a native RTG WAV capture are included in verification reports.
Listening quality and non-AROS driver compatibility still need WinUAE testing.

Additional direct custom-register operands in previously untested stopped,
paused, off-track, best-lap and alternate-opponent paths now go to the shadow
register block. OS input, display and audio adapters own the real devices.

## Display traffic and test environment

Gameplay still writes its final chunky frame directly. AGA has one C2P to the
hidden Chip RAM buffer; RTG has one WriteChunkyPixels call. No additional gameplay
screen copy or per-pixel palette pass was added. Asset loads and flyover backup
copies occur only at phase boundaries. Results are drawn once on entry.

Native checks use an isolated FS-UAE A1200/68030, 2 MB Chip / 8 MB Fast, AROS ROM,
and uaegfx for RTG. A host-only SDL workaround initializes video when FS-UAE asks
for a display mode before doing so. It does not alter Amiga emulation and is not
part of the delivered Amiga executable. Earlier released archives are preserved.
