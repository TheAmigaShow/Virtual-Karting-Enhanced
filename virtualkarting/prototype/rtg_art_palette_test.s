        section code,code
        dc.l rtg_layout_make,rtg_layout_maps,rtg_art_palette,rtg_art_prepare_palette
        include 'build/rtg_layout.i'
        include 'prototype/rtg_muldiv.s'
        include 'prototype/rtg_fast320.s'
