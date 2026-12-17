; Exact 320-sample span over the pretranslated texture. Half steps are hoisted
; out of the pixel loop. Alternating ceil/floor steps preserve odd signed steps
; and original 32-bit accumulator wrap; no approximate reciprocals/sampling.
; Same output registers as vk_span1x1_mapped; preserves d6/d7 and a1/a4-a6.
        section code,code
vk_span1x1_fast:
        movem.l d6-d7,-(sp)
        move.l d7,d2
        asr.l #1,d2
        move.l d2,a2
        sub.l d2,d7
        sub.l d2,d0
        move.l d6,d2
        asr.l #1,d2
        move.l d2,a3
        sub.l d2,d6
        sub.l d2,d1
        move.l #$7fe00,d4
        move.w #159,d5
        cnop 0,4
vk_span1x1_fast_loop:
        sub.l d7,d0
        sub.l d6,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.b (a1,d2.l),(a0)+
        sub.l a2,d0
        sub.l a3,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.b (a1,d2.l),(a0)+
        dbra d5,vk_span1x1_fast_loop
vk_span1x1_fast_loop_end:
        add.l a2,d0
        add.l a3,d1
        movem.l (sp)+,d6-d7
        rts
