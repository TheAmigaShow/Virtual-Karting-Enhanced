# Original sky sampling and direct-render prototype

The textured branch at main+$c2ac uses a fixed nonlinear horizontal sample map.
It is not a uniform rectangular scroll. The unrolled row at $c2ea..$c3c0 uses
overlapping byte/word/long moves, repeats and omissions to turn a 127-byte source
span into 160 destination bytes. Mapping is identical on every row. Thus this
routine establishes horizontal distortion, not a row-dependent vertical warp;
any further curvature in the artwork itself is separate.

For a top-down low-resolution destination row j, the source begins at:

    panorama + 640 * (horizon + 20 + j) + ASR(heading + 1, 1)

The panorama base is the relocated absolute LEA operand at main+$c2ae. The
original draws 51-horizon rows when horizon <=50. Our 320x200 path duplicates
each original sky sample horizontally and vertically. The existing direct row
prototype preserves those samples exactly rather than inventing interpolated
panorama detail.

The other branch, selected when main+$c408 is zero, fills color 6 sky followed
by bands of color 7 and 14. Its early-out is horizon >48, whereas the textured
branch early-outs at >50. These differences, and behavior outside usual camera
ranges, must be accounted for before removing the original background routine.

`tools/build_sky_port.py` executes the original scanline on tagged source bytes
to extract `sky-sampling-map.json`, then generates `prototype/sky_direct.s`.
The new routine accepts a source panorama row, final destination row and palette
LUT, and writes 320 mapped bytes directly. Repeated adjacent samples reuse the
mapped pixel. It requires no legacy rendered-sky intermediate.

`make verify-sky-direct` compares the assembled prototype against execution of
the original scanline for 1,024 headings (0..1023), cycling through source rows
0..70, using random image data and a non-identity palette with collisions. All
pixels match and destination guards remain intact. This is a row-level test,
not full-frame or native-display validation. No speedup has yet been measured.

Native integration is now present in both live builds through `live_sky.s`.
The textured legacy background pass is shortened to its first two rows; these
320 bytes preserve stale-pixel semantics when switching to flat sky at horizon
49/50. The final textured image samples panorama data directly. Flat mode keeps
its original background routine and uses a faster direct mapped fill in the
final renderer. Out-of-range horizons retain the legacy path. A per-frame mode
flag ensures paths that do not invoke the sky routine keep the previous reader.

Full-frame comparisons and measured instruction counts are in
`live-sky-verification.json`; native input/exit results are recorded separately.
These measurements do not establish cycle-accurate 68030 frame rates.
