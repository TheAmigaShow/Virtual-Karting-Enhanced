vk_span_low:
        tst.b mip_enabled
        beq vk_span_low_original
        moveq #1,d4
        bsr mip_select
        tst.l d3
        beq vk_span_low_original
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
        bsr vk_span_low_mip1
        bra .done
.level2:
        adda.l #131072,a1
        bsr vk_span_low_mip2
        bra .done
.level3:
        adda.l #163840,a1
        bsr vk_span_low_mip3
        bra .done
.level4:
        adda.l #172032,a1
        bsr vk_span_low_mip4
        bra .done
.done:
        move.l (sp)+,a1
        rts
; Five samples per loop; pretranslated texture, exact signed/full-map wrap.
vk_span_low_original:
        move.l #$7fe00,d4
        move.w #31,d5
vk_span_low_original_loop:
        rept 5
        sub.l d7,d0
        sub.l d6,d1
        ifd VK2_LOW_BFEXT
        bfexts d0{0:16},d3
        else
        move.l d0,d3
        swap d3
        ext.l d3
        endif
        move.l d1,d2
        and.l d4,d2
        add.l d3,d2
        and.l #$7ffff,d2
        move.b (a1,d2.l),(a0)+
        endr
        dbra d5,vk_span_low_original_loop
vk_span_low_original_loop_end:
        rts
; Five samples per loop; pretranslated texture, exact signed/full-map wrap.
vk_span_low_mip1:
        move.l #$7fe00,d4
        move.w #31,d5
vk_span_low_mip1_loop:
        rept 5
        sub.l d7,d0
        sub.l d6,d1
        ifd VK2_LOW_BFEXT
        bfexts d0{0:16},d3
        else
        move.l d0,d3
        swap d3
        ext.l d3
        endif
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
        endr
        dbra d5,vk_span_low_mip1_loop
vk_span_low_mip1_loop_end:
        rts

; Five samples per loop; pretranslated texture, exact signed/full-map wrap.
vk_span_low_mip2:
        move.l #$7fe00,d4
        move.w #31,d5
vk_span_low_mip2_loop:
        rept 5
        sub.l d7,d0
        sub.l d6,d1
        ifd VK2_LOW_BFEXT
        bfexts d0{0:16},d3
        else
        move.l d0,d3
        swap d3
        ext.l d3
        endif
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
        endr
        dbra d5,vk_span_low_mip2_loop
vk_span_low_mip2_loop_end:
        rts

; Five samples per loop; pretranslated texture, exact signed/full-map wrap.
vk_span_low_mip3:
        move.l #$7fe00,d4
        move.w #31,d5
vk_span_low_mip3_loop:
        rept 5
        sub.l d7,d0
        sub.l d6,d1
        ifd VK2_LOW_BFEXT
        bfexts d0{0:16},d3
        else
        move.l d0,d3
        swap d3
        ext.l d3
        endif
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
        endr
        dbra d5,vk_span_low_mip3_loop
vk_span_low_mip3_loop_end:
        rts

; Five samples per loop; pretranslated texture, exact signed/full-map wrap.
vk_span_low_mip4:
        move.l #$7fe00,d4
        move.w #31,d5
vk_span_low_mip4_loop:
        rept 5
        sub.l d7,d0
        sub.l d6,d1
        ifd VK2_LOW_BFEXT
        bfexts d0{0:16},d3
        else
        move.l d0,d3
        swap d3
        ext.l d3
        endif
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
        endr
        dbra d5,vk_span_low_mip4_loop
vk_span_low_mip4_loop_end:
        rts


vk_span_low_loop equ vk_span_low_original_loop
vk_span_low_loop_end equ vk_span_low_original_loop_end
