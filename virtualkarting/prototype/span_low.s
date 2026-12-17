; Five samples per loop; pretranslated texture, exact signed/full-map wrap.
vk_span_low:
        move.l #$7fe00,d4
        move.w #31,d5
vk_span_low_loop:
        rept 5
        sub.l d7,d0
        sub.l d6,d1
        ifd GROUND_FAST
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
        dbra d5,vk_span_low_loop
vk_span_low_loop_end:
        rts
