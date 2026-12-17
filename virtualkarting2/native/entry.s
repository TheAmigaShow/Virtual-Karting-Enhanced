        movem.l d2-d7/a2-a6,-(sp)
        move.l 4.w,a6
        suba.l a1,a1
        jsr -294(a6)
        move.l d0,a2
        tst.l 172(a2)
        bne .run
        lea 92(a2),a0
        jsr -384(a6)
        lea 92(a2),a0
        jsr -372(a6)
        move.l d0,wb_message
.run:
        bsr game_main
        move.l d0,d7
        tst.l wb_message
        beq .return
        move.l 4.w,a6
        jsr -132(a6)
        move.l wb_message,a1
        jsr -378(a6)
.return:
        move.l d7,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
wb_message: dc.l 0
game_main:
