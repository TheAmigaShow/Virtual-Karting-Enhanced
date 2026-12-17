        section code,code
        dc.l rtg_layout_make,rtg_sky_map,rtg_scene_background,rtg_muldiv,rtg_scene_object
        include 'build/rtg_layout.i'
        include 'prototype/rtg_muldiv.s'
        include 'prototype/rtg_fast320.s'
