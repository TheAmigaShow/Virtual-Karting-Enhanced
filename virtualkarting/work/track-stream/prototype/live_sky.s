; Original soft-stack entry: no CPU stack or register saves here.
; Keep the legacy routine for exceptional ranges and other rendering paths.
live_background:
        cmp.l #-20,snapshot_main+$8494
        blt .legacy
        tst.l snapshot_main+$c408
        bne .textured
        cmp.l #48,snapshot_main+$8494
        bgt .legacy
        move.b #1,live_sky_mode
        bra .legacy
.textured:
        cmp.l #50,snapshot_main+$8494
        bgt .legacy
        move.b #2,live_sky_mode
        ; Preserve the top two legacy rows for the original flat-sky early-out
        ; at horizon 49/50, which deliberately retains previous buffer pixels.
        move.l snapshot_main+$c2ae,a1
        adda.l #63,a1
        move.l snapshot_main+$84a4,d0
        addq.l #1,d0
        asr.l #1,d0
        adda.l d0,a1
        move.l snapshot_main+$8494,d2
        add.l #20,d2
        muls.w #640,d2
        adda.l d2,a1
        move.l snapshot_main+$7146,a0
        adda.l #$6330,a0
        moveq #1,d1
        cmp.l #50,snapshot_main+$8494
        bne .rows
        moveq #0,d1
.rows:
        jmp snapshot_main+$c2ea
.legacy:
        tst.l snapshot_main+$c408
        jmp snapshot_main+$c24e

; d6=bottom-up output row; a4=destination row; a5=palette.
; Called only when live_background has replaced the legacy sky pass.
live_sky_row:
        move.l d6,d0
        lsr.l #1,d0
        neg.l d0
        add.l snapshot_main+$8494,d0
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
        mulu.w #640,d0
        move.l snapshot_main+$c2ae,a0
        adda.l d0,a0
        move.l snapshot_main+$84a4,d1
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
