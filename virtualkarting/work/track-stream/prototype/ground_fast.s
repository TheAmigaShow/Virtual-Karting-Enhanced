vk_span1x1_fast:
        tst.b mip_enabled
        beq vk_span1x1_fast_original
        moveq #0,d4
        bsr mip_select
        tst.l d3
        beq vk_span1x1_fast_original
        move.l a1,-(sp)
        move.l mip_texture,a1
        cmp.l #1,d3
        beq .level1
        cmp.l #2,d3
        beq .level2
        cmp.l #3,d3
        beq .level3
        bra .level4
.level1:
        bsr vk_span1x1_fast_mip1
        bra .done
.level2:
        adda.l #131072,a1
        bsr vk_span1x1_fast_mip2
        bra .done
.level3:
        adda.l #163840,a1
        bsr vk_span1x1_fast_mip3
        bra .done
.level4:
        adda.l #172032,a1
        bsr vk_span1x1_fast_mip4
        bra .done
.done:
        move.l (sp)+,a1
        rts
; Exact 320-sample span over the pretranslated texture. Half steps are hoisted
; out of the pixel loop. Alternating ceil/floor steps preserve odd signed steps
; and original 32-bit accumulator wrap; no approximate reciprocals/sampling.
; Same output registers as vk_span1x1_mapped; preserves d6/d7 and a1/a4-a6.
        section code,code
vk_span1x1_fast_original:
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
vk_span1x1_fast_original_loop:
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
        dbra d5,vk_span1x1_fast_original_loop
vk_span1x1_fast_original_loop_end:
        add.l a2,d0
        add.l a3,d1
        movem.l (sp)+,d6-d7
        rts
; Exact 320-sample span over the pretranslated texture. Half steps are hoisted
; out of the pixel loop. Alternating ceil/floor steps preserve odd signed steps
; and original 32-bit accumulator wrap; no approximate reciprocals/sampling.
; Same output registers as vk_span1x1_mapped; preserves d6/d7 and a1/a4-a6.
        section code,code
vk_span1x1_fast_mip1:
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
vk_span1x1_fast_mip1_loop:
        sub.l d7,d0
        sub.l d6,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.l d2,d3
        lsr.l #2,d2
        and.l #$1ff00,d2
        lsr.l #1,d3
        and.l #255,d3
        or.l d3,d2
        move.b (a1,d2.l),(a0)+
        sub.l a2,d0
        sub.l a3,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.l d2,d3
        lsr.l #2,d2
        and.l #$1ff00,d2
        lsr.l #1,d3
        and.l #255,d3
        or.l d3,d2
        move.b (a1,d2.l),(a0)+
        dbra d5,vk_span1x1_fast_mip1_loop
vk_span1x1_fast_mip1_loop_end:
        add.l a2,d0
        add.l a3,d1
        movem.l (sp)+,d6-d7
        rts

; Exact 320-sample span over the pretranslated texture. Half steps are hoisted
; out of the pixel loop. Alternating ceil/floor steps preserve odd signed steps
; and original 32-bit accumulator wrap; no approximate reciprocals/sampling.
; Same output registers as vk_span1x1_mapped; preserves d6/d7 and a1/a4-a6.
        section code,code
vk_span1x1_fast_mip2:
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
vk_span1x1_fast_mip2_loop:
        sub.l d7,d0
        sub.l d6,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.l d2,d3
        lsr.l #4,d2
        and.l #$7f80,d2
        lsr.l #2,d3
        and.l #127,d3
        or.l d3,d2
        move.b (a1,d2.l),(a0)+
        sub.l a2,d0
        sub.l a3,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.l d2,d3
        lsr.l #4,d2
        and.l #$7f80,d2
        lsr.l #2,d3
        and.l #127,d3
        or.l d3,d2
        move.b (a1,d2.l),(a0)+
        dbra d5,vk_span1x1_fast_mip2_loop
vk_span1x1_fast_mip2_loop_end:
        add.l a2,d0
        add.l a3,d1
        movem.l (sp)+,d6-d7
        rts

; Exact 320-sample span over the pretranslated texture. Half steps are hoisted
; out of the pixel loop. Alternating ceil/floor steps preserve odd signed steps
; and original 32-bit accumulator wrap; no approximate reciprocals/sampling.
; Same output registers as vk_span1x1_mapped; preserves d6/d7 and a1/a4-a6.
        section code,code
vk_span1x1_fast_mip3:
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
vk_span1x1_fast_mip3_loop:
        sub.l d7,d0
        sub.l d6,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.l d2,d3
        lsr.l #6,d2
        and.l #$1fc0,d2
        lsr.l #3,d3
        and.l #63,d3
        or.l d3,d2
        move.b (a1,d2.l),(a0)+
        sub.l a2,d0
        sub.l a3,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.l d2,d3
        lsr.l #6,d2
        and.l #$1fc0,d2
        lsr.l #3,d3
        and.l #63,d3
        or.l d3,d2
        move.b (a1,d2.l),(a0)+
        dbra d5,vk_span1x1_fast_mip3_loop
vk_span1x1_fast_mip3_loop_end:
        add.l a2,d0
        add.l a3,d1
        movem.l (sp)+,d6-d7
        rts

; Exact 320-sample span over the pretranslated texture. Half steps are hoisted
; out of the pixel loop. Alternating ceil/floor steps preserve odd signed steps
; and original 32-bit accumulator wrap; no approximate reciprocals/sampling.
; Same output registers as vk_span1x1_mapped; preserves d6/d7 and a1/a4-a6.
        section code,code
vk_span1x1_fast_mip4:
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
vk_span1x1_fast_mip4_loop:
        sub.l d7,d0
        sub.l d6,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.l d2,d3
        lsr.l #8,d2
        and.l #$7e0,d2
        lsr.l #4,d3
        and.l #31,d3
        or.l d3,d2
        move.b (a1,d2.l),(a0)+
        sub.l a2,d0
        sub.l a3,d1
        bfexts d0{0:16},d3
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.l d2,d3
        lsr.l #8,d2
        and.l #$7e0,d2
        lsr.l #4,d3
        and.l #31,d3
        or.l d3,d2
        move.b (a1,d2.l),(a0)+
        dbra d5,vk_span1x1_fast_mip4_loop
vk_span1x1_fast_mip4_loop_end:
        add.l a2,d0
        add.l a3,d1
        movem.l (sp)+,d6-d7
        rts


vk_span1x1_fast_loop equ vk_span1x1_fast_original_loop
vk_span1x1_fast_loop_end equ vk_span1x1_fast_original_loop_end
