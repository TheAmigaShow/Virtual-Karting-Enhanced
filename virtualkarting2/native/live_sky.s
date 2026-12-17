live_sky_row:
        move.l d6,d0
        lsr.l #1,d0
        neg.l d0
        add.l engine+$c1b0,d0
        cmp.b #2,live_sky_mode
        beq .texture
        add.l #99,d0
        moveq #6,d1
        cmp.l #49,d0
        blt .flat
        bgt .last_band
        moveq #7,d1
        bra .flat
.last_band:
        moveq #14,d1
.flat:
        move.b (a5,d1.w),d1
        move.b d1,d0
        lsl.w #8,d1
        move.b d0,d1
        move.l a4,a1
        move.w #159,d0
.fill:
        move.w d1,(a1)+
        dbra d0,.fill
        rts
.texture:
        add.l #119,d0
        add.l d0,d0
        mulu.w #640,d0
        lea h7+$85000,a0
        adda.l d0,a0
        move.l engine+$c1c0,d1
        addq.l #1,d1
        asr.l #1,d1
        adda.l d1,a0
        move.l a4,a1
        move.l a5,a2
        bra sky_row_direct
        include 'sky_direct.s'
        section live_sky_state,bss
live_sky_mode: ds.l 1
        section code,code
