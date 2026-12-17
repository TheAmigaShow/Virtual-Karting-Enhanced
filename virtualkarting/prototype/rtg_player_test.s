        section code,code
        dc.l rtg_layout_make,rtg_player_layout,rtg_player_prepare,rtg_player_blit
        include 'build/rtg_layout.i'
        include 'prototype/rtg_muldiv.s'
        include 'prototype/rtg_fast320.s'
