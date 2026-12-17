        section code,code
        dc.l rtgv_transition_begin,rtgv_transition_finish,rtgv_pending_palette
        dc.l session_phase,session_palette_dirty,gfxbase,rtg_screen,rtgv_black_palette
        include 'prototype/rtg_transition.s'
        section test_state,bss
rtgv_pending_palette: ds.l 1
session_phase: ds.l 1
session_palette_dirty: ds.l 1
gfxbase: ds.l 1
rtg_screen: ds.l 1
