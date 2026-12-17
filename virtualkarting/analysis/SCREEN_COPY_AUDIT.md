# Live display copy audit

Audited current working sources, 2026-12-05. This describes the revised code,
not a claim that the previously distributed archive contains every optimization.

## AGA

`live_render` composites ground, objects, HUD and cockpit into `chunky`.
`vk_display_integration.s` passes that buffer directly to Kalms C2P with
`back_buffer` as the destination. After WaitTOF it exchanges front/back pointers
and updates the Copper bitplane addresses. No planar-to-planar copy or blit occurs.
The two 64,000-byte Chip RAM buffers provide hidden-buffer rendering; exchanging
them does not copy their contents. There is no per-frame full-screen clear.

`tools/audit_c2p_traffic.py` executes the assembled C2P harness with memory hooks:
128,000 chunky bytes read, eight padding bytes read, 64,000 planar bytes written,
zero planar bytes read. Every destination byte is written exactly once. The
result matches independent bitplane packing. Kalms performs two source passes,
one for each four-bit group; these are conversion passes, not staging copies.
Replacing this with a single-read converter requires a separate 68030 cycle and
Chip RAM contention benchmark; fewer reads alone do not establish higher speed.

The 64,000-byte background `.copy` loop in the shared display source is inside
the static-preview branch and is excluded from LIVE_RACE. Initial C2P runs once
before opening the display. The planar file write runs only after exit.

## RTG

`vk_live_rtg.s` supplies the same completed `chunky` buffer directly to one
graphics.library WriteChunkyPixels call per presented frame: 320x200, pitch320.
There is no application staging buffer, C2P, RGB expansion, extra blit or
full-screen clear in this loop. The `.copy` loop is mode metadata copied during
startup, not image data. The chunky file dump runs only after exit.

The one 64,000-byte upload remains necessary for this portable RastPort backend.
Driver-internal staging has not been measured on the user's WinUAE/P96 setup.
Direct framebuffer rendering would require a driver-specific locked bitmap,
pitch handling and safe presentation. It can also make read/modify/write sprite
composition slower than Fast RAM rendering followed by one upload. Do not remove
the upload without implementing and benchmarking a replacement presentation path.
WaitTOF after WriteChunkyPixels is pacing, not a guarantee of tear-free RTG flips.

## Shared remaining work

The redundant 64,000-byte palette-remap pass has already been removed in the
working revision: palette indices are mapped while each pixel is rendered.
The discarded original low-resolution ground pass is also bypassed.

The direct sky integration now samples the textured panorama straight into the
final chunky buffer with the exact original nonlinear sampling. Only the top
two legacy rows (320 bytes) remain updated for stale-pixel compatibility at
flat-sky horizon edges. Flat sky keeps the original legacy fill and uses a direct
mapped fill for final pixels; exceptional horizons retain the legacy path.
See SKY_RENDERING.md and live-sky-verification.json for the comparison results.

Small 84-byte object descriptors and 44-byte diagnostic trace records are state
copies, not screen copies. Full-frame render/C2P work on zero-physics-tick frames
is another possible optimization, but needs verification that legacy frame
routines do not independently advance animation or other visible state.
