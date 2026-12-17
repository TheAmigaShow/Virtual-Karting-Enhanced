; Selected resolution -> checked layout, Fast RAM surface and startup maps.
; Normal stack ABI for the freestanding C functions. Never touches AGA state.
        section code,code
rtgv_surface_open:
        movem.l d2-d7/a2-a6,-(sp)
        move.l rtgv_height,-(sp)
        move.l rtgv_width,-(sp)
        pea rtgv_layout
        jsr rtg_layout_make
        lea 12(sp),sp
        tst.l d0
        beq .failed
        move.l 4.w,a6
        move.l rtgv_layout+12,d0
        move.l #$10005,d1            ; CLEAR | FAST | PUBLIC
        jsr -684(a6)                 ; AllocVec
        move.l d0,rtgv_surface
        beq .failed
        pea rtgv_ybounds
        pea rtgv_xbounds
        pea rtgv_ymap
        pea rtgv_xmap
        pea rtgv_layout
        jsr rtg_layout_maps
        lea 20(sp),sp
        moveq #1,d0
        bra .done
.failed:
        moveq #0,d0
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgv_surface_close:
        movem.l d0-d1/a0-a1/a6,-(sp)
        move.l rtgv_surface,d0
        beq .done
        move.l d0,a1
        move.l 4.w,a6
        jsr -690(a6)                 ; FreeVec
        clr.l rtgv_surface
.done:
        movem.l (sp)+,d0-d1/a0-a1/a6
        rts
        section rtgv_surface_state,bss
rtgv_surface: ds.l 1
rtgv_layout: ds.l 11
rtgv_xmap: ds.l 1920
rtgv_ymap: ds.l 1200
rtgv_xbounds: ds.l 321
rtgv_ybounds: ds.l 201
