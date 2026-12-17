; Captured game's non-attached 64-pixel HUD sprite lists -> 320x200 Fast RAM.
; a0=8 pointers, a1=destination, a2=8*16-byte LUTs (by channel).
; HUD channels are drawn 7..0 to preserve hardware sprite priority.
; Standard 16-byte headers; stops on empty/inverted or attached segments.
        section code,code
        dc.l hud_composite
hud_composite:
        movem.l d2-d7/a2-a6,-(sp)
        lea -20(sp),sp
        move.l a0,a3
        move.l a1,a4
        move.l a2,a5
        moveq #7,d7
.channel:
        move.l (a3,d7.l*4),a6
        moveq #63,d6
.segment:
        moveq #0,d2
        move.w (a6),d2
        moveq #0,d3
        move.w 8(a6),d3
        btst #7,d3
        bne .next_channel
        move.l d2,d0
        lsr.w #8,d0
        btst #2,d3
        beq .start
        add.l #256,d0
.start:
        move.l d3,d1
        lsr.w #8,d1
        btst #1,d3
        beq .end
        add.l #256,d1
.end:
        sub.l d0,d1
        ble .next_channel
        cmp.l #512,d1
        bgt .next_channel
        move.l d1,16(sp)
        sub.l #65,d0
        move.l d0,12(sp)
        and.l #255,d2
        add.l d2,d2
        and.l #1,d3
        add.l d3,d2
        sub.l #128,d2
        move.l d2,8(sp)
        lea 16(a6),a0
        move.l a0,(sp)
        lea hud_zero,a0
        move.l a0,4(sp)
        move.l d7,d0
        lsl.l #4,d0
        lea (a5,d0.l),a2
        move.l a4,a1
        move.l sp,a0
        bsr hud_sprite2
        move.l 16(sp),d0
        addq.l #1,d0
        lsl.l #4,d0
        adda.l d0,a6
        dbra d6,.segment
.next_channel:
        dbra d7,.channel
        lea 20(sp),sp
        movem.l (sp)+,d2-d7/a2-a6
        rts
hud_zero: dc.l 0
        include 'hud_sprite2.s'
        include 'cockpit_composite.s'

        include 'chunky_group_tables.s'
