; Original full-width affine setup -> native 1x1 frame configuration.
; Entered at main+$caa0 with the original hardware-register stack. No stack use.
live_affine_ready:
        clr.l live_affine_config+36
        clr.l live_affine_config+40
        move.l #160,live_affine_config+44
        move.l #100,live_affine_config+48
        move.l #snapshot_main+$cb30,live_affine_return
        bra live_affine_collect
live_affine_narrow:
        move.l #32,live_affine_config+36
        clr.l live_affine_config+40
        move.l #96,live_affine_config+44
        move.l #100,live_affine_config+48
        move.l #snapshot_main+$cd3a,live_affine_return
        bra live_affine_collect
live_affine_crop:
        move.l #2,live_affine_config+36
        move.l #156,live_affine_config+44
        move.l #snapshot_main+$e710,live_affine_return
        bra live_affine_crop_common
live_affine_crop_narrow:
        move.l #47,live_affine_config+36
        move.l #66,live_affine_config+44
        move.l #snapshot_main+$e9ca,live_affine_return
live_affine_crop_common:
        move.l #1,live_affine_config+40
        move.l #96,live_affine_config+48
live_affine_collect:
        move.b #1,live_affine_mode
        move.l d0,live_affine_config
        move.l d1,live_affine_config+4
        move.l d7,live_affine_config+8
        move.l d6,live_affine_config+12
        move.l snapshot_main+$c7cc,d2
        neg.l d2
        move.l d2,live_affine_config+16
        move.l snapshot_main+$c7d0,live_affine_config+20
        move.l snapshot_main+$cab8,live_affine_config+24
        move.l #chunky,live_affine_config+28
        move.l #race_track_lut,live_affine_config+32
        jmp ([live_affine_return])
        dc.b 'VKAF'
        dc.l live_affine_mode,live_affine_config,snapshot_main,affine_clipped1x1
        include 'affine1x1.s'
        section affine_state,bss
live_affine_mode: ds.l 1
live_affine_config: ds.l 13
live_affine_return: ds.l 1
        section code,code
