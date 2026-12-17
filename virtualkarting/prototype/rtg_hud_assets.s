        section code,code
rtgv_hud_open:
        movem.l d2-d7/a2-a6,-(sp)
        pea rtgv_hud_cache
        pea rtgv_layout
        jsr rtg_hud_layout
        addq.l #8,sp
        tst.l d0
        beq .done
        move.l #$10001,d1
        move.l 4.w,a6
        jsr -684(a6)
        move.l d0,rtgv_hud_pixels
        beq .done
        move.l d0,-(sp)
        pea rtgv_hud_cache
        pea rtgv_layout
        jsr rtg_hud_prepare
        lea 12(sp),sp
        moveq #1,d0
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgv_hud_close:
        movem.l d0-d1/a0-a1/a6,-(sp)
        move.l rtgv_hud_pixels,d0
        beq .done
        move.l d0,a1
        move.l 4.w,a6
        jsr -690(a6)
        clr.l rtgv_hud_pixels
.done:
        movem.l (sp)+,d0-d1/a0-a1/a6
        rts
        section rtgv_hud_state,bss
rtgv_hud_pixels: ds.l 1
rtgv_hud_cache: ds.l 2021
