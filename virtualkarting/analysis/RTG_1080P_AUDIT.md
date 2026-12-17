# RTG 1920x1080 audit — 11 December 2026

Read-only review of the accepted stronger-filter source, not a 1080p timing run.
No rendering changes made. Latest paired native timings cover320x200/256;
resolution oracle checks covered up to1280x720, not a native1080p display run.

1920x1080 is accepted by rtg_layout_make. Its even dimensions select assembly
rtg_ground_cached and rtg_sky_span in both1x1 and2x2; they do not invoke the
odd-edge scalar mip pass. Ground and mip selection use per-span setup, with
no per-pixel division. Bent-sky column offsets are prepared up front. Mip LOD
uses actual sample increments, so it remains projection/resolution dependent.

Direct P96/CGX drawing redirects rtgv_surface to the locked hidden bitmap and
uses its pitch. Successful direct frames avoid a Fast RAM full-screen upload;
unsupported/failed mappings retain the buffered fallback. A Fast RAM surface
is still allocated for fallback, bitmap screens and snapshot handling. Driver
performance and actual direct activation must be checked on the target setup.

HUD pattern expansions and player poses are prepared at startup. Their runtime
composition still touches scaled pixels: preparation removes resampling work,
not the cost of transparency, palette lookup and writing the resulting artwork.

Concrete remaining opportunities:
- rtg_object.c enables its precomputed source offsets and quotient/remainder
  row stepping only at320x240/256. The1080p general path still calls rtg_muldiv
  per object row and performs orientation/clamp/source addressing per pixel.
  Extending that strategy with safe reusable scratch storage is a candidate.
- High-resolution HUD composition in rtg_hud.c traverses pattern pixels and
  writes vertical runs. Larger contiguous spans or prepared translated runs
  merit profiling. Player blits remain per-pixel masked copies from an atlas.
- rtg_scene.c has height-specific increment setup only for240/256;1080p uses
  general per-row multiply/divide setup. Cost is per row, not per ground pixel.

An8-bit1920x1080 visible surface is2,073,600bytes,32.4times320x200. At50fps,
one complete visible write pass alone is103.68MB/s, before overlays, texture
reads or display scanout.2x2 quarters scene samples but still fills the full
output surface. This is workload arithmetic, not a prediction of actual FPS.

Conclusion: the optimised scene/display paths extend to1080p, but it is not
established as optimal. Profile ground/sky/objects/HUD/player/display separately
at1920x1080 in1x1/2x2 on the user's WinUAE setup before choosing the next change.


## Follow-up implementation

The user authorised generalising the faster object path and paired benchmarks.
That successor uses the offset table/row stepping at all supported resolutions,
with7680B reusable scratch. See RTG_OBJECT_ALLRES_BENCHMARK.md for the native
320x256,1280x720 and1920x1080 comparison; the initial unmeasured status above is
historical. The saved milestone and its documentation remain unchanged.
