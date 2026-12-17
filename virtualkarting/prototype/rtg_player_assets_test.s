        section code,code
        dc.l rtgv_player_open,rtgv_player_close,rtgv_layout,rtgv_player_pixels,rtgv_player_atlas,rtg_layout_make
        include 'prototype/rtg_player_assets.s'
        include 'build/rtg_layout.i'
        include 'prototype/rtg_muldiv.s'
        include 'prototype/rtg_fast320.s'
        section test_data,data
snapshot_h5: incbin 'build/snapshot_chip.bin',$22f60,$94c0
cockpit_lut: incbin 'build/integration-cockpit-lut.bin'
        section test_state,bss
rtgv_layout: ds.l 11
rtgv_surface: ds.l 1
live_pairs: ds.l 15
snapshot_main: ds.b $f1a0
