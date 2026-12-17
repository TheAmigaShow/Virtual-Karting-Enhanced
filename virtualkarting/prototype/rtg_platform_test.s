        section code,code
        dc.b 'VKVP'
        dc.l rtgv_request_mode,rtgv_filter_mode,rtgv_surface_open,rtgv_surface_close
        dc.l rtgv_width,rtgv_height,rtgv_surface,rtgv_layout,gfxbase,rtg_modeinfo
        include 'prototype/rtg_mode_request.s'
        include 'prototype/rtg_surface.s'
        include 'build/rtg_layout.i'
        include 'prototype/rtg_muldiv.s'
        include 'prototype/rtg_fast320.s'
        section test_data,data
gfxbase: dc.l 0
intuitionbase: dc.l 0
        section test_state,bss
rtg_modeinfo: ds.b 128
