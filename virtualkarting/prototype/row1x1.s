; Perspective parameters for original rows and newly sampled half-rows.
; a0 -> camera: horizon, x, y, height numerator, angle (five longs)
; a1 -> original four 1024-long trigonometric tables
; d0 = original logical row * 2 (odd = a new half-row)
; Returns d0=x, d1=y, d6=y step, d7=x step for vk_span1x1.
; Clobbers d2-d5; a0/a1 preserved. Original 32-bit multiply wrap retained.
; Caller must clip rows as the original renderer does and keep angle 0..1023.
; Doubled horizon/row subtraction and final quotient must fit signed 32 bits.
        section code,code
        dc.l vk_row1x1
vk_row1x1:
        move.l (a0),d5
        add.l d5,d5
        sub.l d5,d0
        move.l d0,d5
        bne .denominator
        moveq #2,d5
.denominator:
        move.l 12(a0),d3
        move.l d3,d2
        asr.l #8,d2
        asr.l #8,d2
        asr.l #8,d2
        asr.l #7,d2
        add.l d3,d3
        addx.l d2,d2
        divs.l d5,d2:d3
vk_row_steps:
        move.l 16(a0),d2
        move.l (a1,d2.l*4),d6
        muls.l d3,d6
        asr.l #8,d6
        asr.l #3,d6
        move.l $1000(a1,d2.l*4),d7
        muls.l d3,d7
        asr.l #4,d7
        move.l $2000(a1,d2.l*4),d0
        muls.l d3,d0
        sub.l 4(a0),d0
        sub.l #$10000000,d0
        asr.l #4,d0
        neg.l d0
        move.l $3000(a1,d2.l*4),d1
        muls.l d3,d1
        sub.l 8(a0),d1
        add.l #$20100000,d1
        asr.l #8,d1
        asr.l #3,d1
        rts

; Original logical rows only: row2 is even, so cancel the factor of two
; before division. Identical signed quotient, without a 64-bit dividend.
vk_row_low:
        asr.l #1,d0
        sub.l (a0),d0
        move.l d0,d5
        bne .denominator
        moveq #1,d5
.denominator:
        move.l 12(a0),d3
        divs.l d5,d3
        bra vk_row_steps
