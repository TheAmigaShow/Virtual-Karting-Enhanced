        section code,code
        dc.l rtgv_hud_open,rtgv_hud_close,rtgv_layout,rtgv_hud_pixels,rtgv_hud_cache,rtg_layout_make
        include 'prototype/rtg_hud_assets.s'
        include 'build/rtg_layout.i'
        include 'prototype/rtg_muldiv.s'
        include 'prototype/rtg_fast320.s'
        section test_state,bss
rtgv_layout: ds.l 11
