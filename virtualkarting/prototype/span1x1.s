; Experimental 68030 texture span: 160 original samples + 160 midpoint samples.
; Preserves original samples at even output positions, including odd signed steps.
; a0=320-byte destination, a1=texture base (original game's guard/wrap layout)
; d0=original x accumulator, d1=original y accumulator
; d6=original y step, d7=original x step
; Clobbers d0-d5/a0/a2-a3. d6/d7 and a1 preserved.
        section code,code
        dc.l vk_span1x1,vk_span1x1_wrapped,vk_span1x1_mapped
vk_span1x1:
        move.l #$7fe00,d4
        move.w #159,d5
.loop:
        sub.l d7,d0
        sub.l d6,d1
        move.l d0,d3
        swap d3
        move.l d1,d2
        and.l d4,d2
        add.w d3,d2
        move.b (a1,d2.l),(a0)+
        move.l d0,a2
        move.l d1,a3
        move.l d7,d2
        asr.l #1,d2
        sub.l d2,d0
        move.l d6,d2
        asr.l #1,d2
        sub.l d2,d1
        move.l d0,d3
        swap d3
        move.l d1,d2
        and.l d4,d2
        add.w d3,d2
        move.b (a1,d2.l),(a0)+
        move.l a2,d0
        move.l a3,d1
        dbra d5,.loop
        rts

; Correct signed horizontal coordinate and wrap across the whole texture.
; The legacy ADD.W above incorrectly jumps by 64 KiB at block boundaries.
vk_span1x1_wrapped:
        move.l #$7fe00,d4
        move.w #159,d5
.loop:
        sub.l d7,d0
        sub.l d6,d1
        move.l d0,d3
        swap d3
        ext.l d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.b (a1,d2.l),(a0)+
        move.l d0,a2
        move.l d1,a3
        move.l d7,d2
        asr.l #1,d2
        sub.l d2,d0
        move.l d6,d2
        asr.l #1,d2
        sub.l d2,d1
        move.l d0,d3
        swap d3
        ext.l d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.b (a1,d2.l),(a0)+
        move.l a2,d0
        move.l a3,d1
        dbra d5,.loop
        rts

; Same wrapped samples, mapped at the write using a5=LUT256.
vk_span1x1_mapped:
        move.l #$7fe00,d4
        move.w #159,d5
.loop:
        sub.l d7,d0
        sub.l d6,d1
        move.l d0,d3
        swap d3
        ext.l d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        moveq #0,d3
        move.b (a1,d2.l),d3
        move.b (a5,d3.w),(a0)+
        move.l d0,a2
        move.l d1,a3
        move.l d7,d2
        asr.l #1,d2
        sub.l d2,d0
        move.l d6,d2
        asr.l #1,d2
        sub.l d2,d1
        move.l d0,d3
        swap d3
        ext.l d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        moveq #0,d3
        move.b (a1,d2.l),d3
        move.b (a5,d3.w),(a0)+
        move.l a2,d0
        move.l a3,d1
        dbra d5,.loop
        rts
