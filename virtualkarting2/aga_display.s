; Input a0 = full chunky buffer, a1 = back buffer, plane stride 8000.
; Menus and the frozen results screen are always 320x200.
        section code,code
        dc.b 'VKCP'
        dc.l resolution_c2p
resolution_c2p:
        ifd AGA_DIRECT_LOW
        cmp.l #3,session_phase
        bne .full
        tst.b resolution_active
        beq .full
        tst.b engine+$7957
        bne .full
        move.l a1,-(sp)
        lea scene_low_buffer,a0
        bsr c2p2x2_fixed
        move.l (sp),a1
        tst.b flyover_active
        bne .no_overlay
        bsr planar_overlays
.no_overlay:
        move.l (sp)+,a1
        move.l aga_notice,d0
        beq .done
        movem.l d2/a2,-(sp)
        lea 187*40+12(a1),a1
        move.l d0,a0
        moveq #7,d2
.plane:
        move.l a1,a2
        moveq #8,d1
.row:
        rept 4
        move.l (a0)+,(a2)+
        endr
        lea 24(a2),a2
        dbra d1,.row
        lea 8000(a1),a1
        dbra d2,.plane
        movem.l (sp)+,d2/a2
.done:
        rts
        endif
.full:
        bra c2p1x1_8_c5_030
        ifd AGA_DIRECT_LOW
        include 'aga_overlay.s'
        include 'c2p2x2_fixed.s'
        section aga_notices,data
aga_notice: dc.l 0
aga_notice_off: incbin '../virtualkarting/work/filter-extra/notice-off_planar.bin'
aga_notice_on: incbin '../virtualkarting/work/filter-extra/notice-on_planar.bin'
aga_notice_extra: incbin '../virtualkarting/work/filter-extra/notice-extra_planar.bin'
        section code,code
        endif
