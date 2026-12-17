; Full-resolution sprite overlays directly onto 8 planar bitplanes.
; a0 descriptor, a1 plane0, a2 original LUT. Clips before touching destination.
; Opaque source colour zero after remapping remains opaque. Non-reentrant.
        section code,code
        dc.b 'VKPO'
        dc.l planar_sprite2,planar_cockpit,planar_hud
planar_sprite2:
        movem.l d2-d7/a2-a6,-(sp)
        move.l a2,d0
        sub.l #hud_lut,d0
        lsr.l #4,d0
        lea planar_hud_maps,a3
        move.l (a3,d0.l*4),planar_map
        lea planar_fast_hud_maps,a3
        move.l (a3,d0.l*4),planar_fast_map
        move.b #2,planar_depth
        bra planar_sprite_begin
planar_cockpit:
        movem.l d2-d7/a2-a6,-(sp)
        move.l #planar_map_kart,planar_map
        move.l #planar_store_kart,planar_fast_map
        move.b #4,planar_depth
planar_sprite_begin:
        move.l a0,a6
        move.l a1,a5
        move.l (a0),a3
        move.l 4(a0),a4
        move.l 16(a0),d0
        ble .return
        cmp.l #512,d0
        bgt .return
        move.l 8(a0),d1
        cmp.l #-64,d1
        ble .return
        cmp.l #320,d1
        bge .return
        move.l 12(a0),d1
        move.l d1,planar_y
        add.l d1,d0
        ble .return
        move.l d0,planar_end_y
.row:
        move.l planar_y,d0
        cmp.l #200,d0
        bge .return
        tst.l d0
        bmi .next_row
        mulu.w #40,d0
        lea (a5,d0.l),a1
        move.l a1,planar_row
        clr.l planar_half
.block:
        move.l 8(a6),d5
        add.l planar_half,d5
        moveq #32,d7
        moveq #0,d6
        tst.l d5
        bpl .left_ok
        move.l d5,d6
        neg.l d6
        add.l d5,d7
        moveq #0,d5
.left_ok:
        move.l #320,d4
        sub.l d5,d4
        cmp.l d4,d7
        ble .right_ok
        move.l d4,d7
.right_ok:
        tst.l d7
        ble .next_block
        move.l d5,planar_x
        move.l d7,planar_width
        move.l planar_half,d4
        lsr.l #3,d4
        move.l (a3,d4.l),d0
        move.l 8(a3,d4.l),d1
        moveq #0,d2
        moveq #0,d3
        cmp.b #4,planar_depth
        bne .extract
        move.l (a4,d4.l),d2
        move.l 8(a4,d4.l),d3
.extract:
        bfextu d0{d6:d7},d0
        bfextu d1{d6:d7},d1
        bfextu d2{d6:d7},d2
        bfextu d3{d6:d7},d3
        move.l d0,d4
        or.l d1,d4
        or.l d2,d4
        or.l d3,d4
        beq .next_block
        move.l d4,planar_opaque
        not.l d4
        move.l d4,planar_keep
        cmp.l #32,planar_width
        bne .map_buffer
        move.l planar_x,d5
        move.l d5,d6
        and.l #7,d6
        bne .map_buffer
        lsr.l #3,d5
        move.l planar_row,a1
        adda.l d5,a1
        lea 24000(a1),a1
        move.l planar_opaque,d7
        move.l planar_fast_map,a0
        jsr (a0)
        bra .next_block
.map_buffer:
        move.l planar_map,a0
        jsr (a0)
        move.l planar_row,a1
        lea planar_mapped,a0
        move.l planar_x,d5
        move.l planar_width,d7
        move.l planar_keep,d6
        not.l d6
        moveq #7,d0
.plane:
        bfextu (a1){d5:d7},d1
        and.l planar_keep,d1
        move.l (a0)+,d2
        and.l d6,d2
        or.l d2,d1
        bfins d1,(a1){d5:d7}
        adda.l #8000,a1
        dbra d0,.plane
.next_block:
        add.l #32,planar_half
        cmp.l #64,planar_half
        blt .block
.next_row:
        lea 16(a3),a3
        lea 16(a4),a4
        addq.l #1,planar_y
        move.l planar_y,d0
        cmp.l planar_end_y,d0
        blt .row
.return:
        movem.l (sp)+,d2-d7/a2-a6
        rts

; a1=target bitplane buffer. Same order as race_frame1x1.
planar_overlays:
        movem.l d2-d7/a2-a6,-(sp)
        move.l a1,a5
        lea live_heads,a0
        lea hud_lut,a2
        bsr planar_hud
        lea live_pairs,a4
        moveq #2,d7
.pair:
        move.l a4,a0
        move.l a5,a1
        lea cockpit_lut,a2
        bsr planar_cockpit
        adda.l #20,a4
        dbra d7,.pair
        movem.l (sp)+,d2-d7/a2-a6
        rts
        include 'planar_hud.s'
        include 'planar_palette.s'
        include 'planar_stores.s'
        section planar_overlay_state,bss
planar_map: ds.l 1
planar_fast_map: ds.l 1
planar_y: ds.l 1
planar_end_y: ds.l 1
planar_half: ds.l 1
planar_row: ds.l 1
planar_x: ds.l 1
planar_width: ds.l 1
planar_keep: ds.l 1
planar_opaque: ds.l 1
planar_mapped: ds.l 8
planar_depth: ds.b 1
        even
        section code,code
