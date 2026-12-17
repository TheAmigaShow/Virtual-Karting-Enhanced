        section code,code
        dc.l rtgd_open,rtgd_begin,rtgd_end,rtgd_present,rtgd_snapshot,rtgd_close
        dc.l rtgv_surface,rtgv_layout,rtgv_width,rtgv_height,rtgv_legacy_fast
        dc.l intuitionbase,gfxbase,rtg_screen,session_phase,rtgv_scene_ready
        dc.l rtgd_status,rtgd_backend,rtgd_frames,rtgd_enabled,rtgd_rendered
        dc.l live_frame_config,live_affine_config,rtgv_framebuffer,chunky
        include 'prototype/rtg_direct.s'
        section fixture,bss
rtgv_surface: ds.l 1
rtgv_layout: ds.l 11
rtgv_width: ds.l 1
rtgv_height: ds.l 1
rtgv_legacy_fast: ds.l 1
intuitionbase: ds.l 1
gfxbase: ds.l 1
rtg_screen: ds.l 1
session_phase: ds.l 1
rtgv_scene_ready: ds.l 1
rtgv_pending_palette: ds.l 1
rtgv_transition_hidden: ds.l 1
rtgv_black_palette: ds.l 770
live_frame_config: ds.l 12
live_affine_config: ds.l 13
rtgv_framebuffer: ds.l 1
chunky: ds.b 64000
