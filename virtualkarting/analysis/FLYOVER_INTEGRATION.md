# Flyover integration checkpoint

The user's requirement is to use the new renderer for the flyover, preserving
original camera motion and object placement. The original full-width affine
path is main+$c96c, selected by the frame dispatcher when c7dc is clear, e0e is
nonzero and c7de is clear. It is distinct from the perspective race renderer.

`affine1x1.s` renders 320x200 indexed pixels into the shared Fast RAM buffer.
It preserves the original independent row/column accumulator quantization and
inserts half-step samples horizontally and vertically. Texture coordinates wrap
at the 512x1024 boundary. Palette mapping happens while writing output.

`live_affine.s` intercepts main+$caa0 after the original camera/zoom calculation
and before the old raster loop. It collects initial coordinates, column steps,
row steps and the current texture pointer without using the hardware-register
stack. The frame bridge dispatches to the new renderer, then continues through
the existing object, HUD and cockpit composition. A per-frame flag prevents
stale affine state from affecting perspective frames. Both native executables
compile with this path enabled, but their current entry still resumes a saved
race; no flyover selector or fresh-start handoff is distributed yet.

Verification:
- Eight angle/zoom cases: 128,000 original sample positions exact; 512,000 output
  pixels match an independent arithmetic oracle; destination guards intact.
- Five forced affine dispatch cases in each complete AGA/RTG executable: captured
  ground output matches the oracle before object/HUD composition, and the full
  frame returns with normal stack intact. Custom hardware addresses are unmapped.
- Existing native driving traces replay through the changed executables with
  exact physics and final perspective output (see regression logs/reports).

Pending: reduced-width branch at $cb44 and cropped affine entry $e50c, complete
flyover scene/palette/object validation, native flyover presentation, and normal
startup/menu handoff into the new display backends. Revision 3 remains the last
released build. The new code is not yet a completed flyover release.

The startup probe now applies five compatibility edits already present in the
supplied WHDLoad slave, in RAM only. Native AROS observations reached intro,
track/race display, pause and return to title on Esc from a fresh DOS launch with
PROGDIR resources. Original display corruption remains visible. The diagnostic
calibration bypass and timing clamps are not production timing integration.

## Clipping and original scripted flyover prelude

All four affine variants are now intercepted after their original setup and
before legacy raster drawing. The new clip entry accepts left/top/width/height
in original pixels and clears only the border regions, not the whole screen.
Original border-clear calls are bypassed because they target unused old buffers.
The source sampling origin remains the original setup result; destination clipping
must not add a second source offset. All 32 angle/zoom/view cases preserve 512,000
original sample positions and match the independent oracle at 2,048,000 pixels.
Forty integrated dispatch cases pass across the AGA and RTG executables.

The actual introductory flyover is distinct from the affine overview modes:
main+$5c4c enables perspective; main+$84ac consumes recorded controls from hunk17,
and main+$6b10 computes the camera. Earlier wording that treated every flyover as
an affine view was incomplete. `live_flyover.s` now runs the original selected
track script with original initial camera values and the existing 50 Hz clock.
The selected captured track uses 1,825 ticks, approximately 36.5 seconds.

`STARTUP_FLYOVER` is a separate development build option. It backs up the relocated
race state once, runs the camera prelude without HUD/cockpit, then restores the
saved race state byte-for-byte. The user can quit throughout. This is explicitly
a prelude-to-saved-race transition, not normal race initialization or menu support.
State backup needs about 2 MB additional RAM. It creates no per-frame state copy.

Native AROS runs on both outputs complete the prelude, transition, steering,
braking and Esc. Recorded timing/input traces replay exactly with CIA/custom
register pages unmapped; final planar/chunky output matches. CPU verification
also checks exact restoration of both complete saved memory regions.

The separate VK-Flyover-AGA-RTG-Preview.zip exposes this prelude for testing.
Revision 3 remains unchanged. Remaining work: original menus/track selection,
fresh race initialization, full scene/palette coverage across tracks, and audio.


AGA capture investigation: the first native prelude run exposed a bottom strip
that did not match the replayed frame. The closest frame matched everywhere
above row 181; differences were concentrated in the low bitplanes. Merely
updating Copper-list pointers after WaitTOF can leave the old list already
fetched for the current frame, while software treats that buffer as writable.
`set_planes` now updates BPLxPT registers during vertical blank as well as the
Copper list. Native image comparison is required before claiming this resolved.

Post-fix AGA validation: the 20-second native screenshot matches replay frame
769 in all 64,000 pixels (zero RGB byte differences). Full native trace replay,
final planar output and Esc return also pass. See native-flyover-aga-capture.json.
