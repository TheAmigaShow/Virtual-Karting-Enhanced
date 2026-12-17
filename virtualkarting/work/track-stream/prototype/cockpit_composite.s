; Grouped fast path for fully visible width; exact original fallback.
        section code,code
cockpit_composite:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 8(a0),d0
        bmi .fallback
        cmp.l #256,d0
        bgt .fallback
        cmpa.l #cockpit_lut,a2
        bne .fallback
        lea chunky_kart_groups,a2
        move.l 16(a0),d7
        ble .return
        cmp.l #512,d7
        bgt .return
        move.l 12(a0),d6
        cmp.l #200,d6
        bge .return
        add.l d6,d7
        ble .return
        cmp.l #200,d7
        ble .bottom
        move.l #200,d7
.bottom:
        moveq #0,d5
        tst.l d6
        bpl .top
        move.l d6,d5
        neg.l d5
        lsl.l #4,d5
        moveq #0,d6
.top:
        sub.l d6,d7
        subq.l #1,d7
        mulu.w #320,d6
        add.l 8(a0),d6
        lea (a1,d6.l),a3
        move.l 4(a0),a1
        adda.l d5,a1
        move.l (a0),a0
        adda.l d5,a0
.row:
        move.l (a0)+,d0
        move.l 4(a0),d1
        move.l (a1)+,d2
        move.l 4(a1),d3
        move.l d0,d4
        or.l d1,d4
        or.l d2,d4
        or.l d3,d4
        bne .nonempty_first
        adda.w #32,a3
        bra .block_done_first
.nonempty_first:
        moveq #0,d6
.group_first:
        bfextu d3{d6:2},d4
        lsl.w #2,d4
        bfextu d2{d6:2},d5
        or.w d5,d4
        lsl.w #2,d4
        bfextu d1{d6:2},d5
        or.w d5,d4
        lsl.w #2,d4
        bfextu d0{d6:2},d5
        or.w d5,d4
        lea (a2,d4.w*4),a4
        move.w (a4),d5
        cmp.w #-1,d5
        beq .skip_first
        and.w (a3),d5
        or.w 2(a4),d5
        move.w d5,(a3)
.skip_first:
        addq.l #2,a3
        addq.l #2,d6
        cmp.w #32,d6
        bne .group_first
.block_done_first:
        move.l (a0)+,d0
        move.l 4(a0),d1
        move.l (a1)+,d2
        move.l 4(a1),d3
        move.l d0,d4
        or.l d1,d4
        or.l d2,d4
        or.l d3,d4
        bne .nonempty_second
        adda.w #32,a3
        bra .block_done_second
.nonempty_second:
        moveq #0,d6
.group_second:
        bfextu d3{d6:2},d4
        lsl.w #2,d4
        bfextu d2{d6:2},d5
        or.w d5,d4
        lsl.w #2,d4
        bfextu d1{d6:2},d5
        or.w d5,d4
        lsl.w #2,d4
        bfextu d0{d6:2},d5
        or.w d5,d4
        lea (a2,d4.w*4),a4
        move.w (a4),d5
        cmp.w #-1,d5
        beq .skip_second
        and.w (a3),d5
        or.w 2(a4),d5
        move.w d5,(a3)
.skip_second:
        addq.l #2,a3
        addq.l #2,d6
        cmp.w #32,d6
        bne .group_second
.block_done_second:
        lea 8(a0),a0
        lea 8(a1),a1
        lea 256(a3),a3
        dbra d7,.row
.return:
        movem.l (sp)+,d2-d7/a2-a6
        rts
.fallback:
        movem.l (sp)+,d2-d7/a2-a6
        bra cockpit_composite_slow

; 68030 attached 64-pixel sprite pair -> top-down 320x200 indexed Fast RAM.
; a0: descriptor {even ptr, odd ptr, signed x, signed y, rows} (five longs)
; a1: 64000-byte destination. a2: 16-byte palette-index LUT.
; Source row: 8 bytes plane0, 8 bytes plane1 in each sprite channel.
; Pixel 0 is transparent BEFORE palette remapping. Clips all four edges.
; Fresh descriptors/payloads can be supplied each frame; no shared state.
        section code,code
        dc.l cockpit_composite,cockpit_remap
cockpit_composite_slow:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 16(a0),d0
        ble .return
        cmp.l #512,d0
        bgt .return
        move.l 8(a0),d5
        cmp.l #-64,d5
        ble .return
        cmp.l #320,d5
        bge .return
        move.l 12(a0),d6
        cmp.l #200,d6
        bge .return
        add.l d6,d0
        ble .return
        move.l d0,-(sp)
        move.l a2,a4
        move.l a1,a5
        move.l (a0),a1
        move.l 4(a0),a2
.row:
        tst.l d6
        bmi .skip_row
        cmp.l #200,d6
        bge .done
        move.l d6,d4
        mulu.l #320,d4
        lea (a5,d4.l),a6
        move.l 8(a0),d5
        moveq #63,d7
.load:
        move.l (a1)+,d0
        move.l 4(a1),d1
        move.l (a2)+,d2
        move.l 4(a2),d3
        move.l d0,d4
        or.l d1,d4
        or.l d2,d4
        or.l d3,d4
        beq .empty_block
.pixel:
        moveq #0,d4
        add.l d3,d3
        addx.l d4,d4
        add.l d2,d2
        addx.l d4,d4
        add.l d1,d1
        addx.l d4,d4
        add.l d0,d0
        addx.l d4,d4
        tst.b d4
        beq .next
        tst.l d5
        bmi .next
        cmp.l #320,d5
        bge .next
        move.b (a4,d4.w),(a6,d5.l)
.next:
        addq.l #1,d5
        subq.w #1,d7
        bmi .row_end
        cmp.w #31,d7
        beq .load
        bra .pixel
.empty_block:
        add.l #32,d5
        sub.w #32,d7
        bpl .load
.row_end:
        addq.l #8,a1
        addq.l #8,a2
        bra .advance
.skip_row:
        lea 16(a1),a1
        lea 16(a2),a2
.advance:
        addq.l #1,d6
        cmp.l (sp),d6
        blt .row
.done:
        addq.l #4,sp
.return:
        movem.l (sp)+,d2-d7/a2-a6
        rts

; a0=frame, a1=256-byte source-index -> joint-index table.
; Remap exactly one 320x200 frame before compositing. a0/d0/d1 clobbered.
cockpit_remap:
        move.l d2,-(sp)
        move.l #64000,d2
        moveq #0,d0
.remap:
        move.b (a0),d0
        move.b (a1,d0.w),d1
        move.b d1,(a0)+
        subq.l #1,d2
        bne .remap
        move.l (sp)+,d2
        rts
