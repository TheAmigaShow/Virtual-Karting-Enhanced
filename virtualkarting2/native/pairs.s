        lea h25,a3
        lea pairs,a4
        moveq #0,d7
.pair:
        move.l d7,d0
        lsl.l #3,d0
        lea $11be(a3,d0.l),a0
        moveq #0,d1
        moveq #0,d2
        move.w (a0),d1
        move.w $18(a0),d2
        move.l d1,d3
        lsr.l #8,d3
        btst #2,d2
        beq .y
        add.l #256,d3
.y:
        move.l d2,d4
        lsr.l #8,d4
        btst #1,d2
        beq .end
        add.l #256,d4
.end:
        sub.l d3,d4
        tst.l d3
        bne .visible
        moveq #0,d4
.visible:
        and.l #255,d1
        add.l d1,d1
        and.l #1,d2
        add.l d2,d1
        sub.l #128,d1
        sub.l #65,d3
        add.l d0,d0
        lea $1224(a3,d0.l),a0
        moveq #0,d0
        move.w 2(a0),d0
        swap d0
        move.w 6(a0),d0
        move.l d0,(a4)+
        moveq #0,d0
        move.w 10(a0),d0
        swap d0
        move.w 14(a0),d0
        move.l d0,(a4)+
        sub.l -8(a4),d0
        lsr.l #4,d0
        cmp.l d0,d4
        ble .rows_ok
        move.l d0,d4
.rows_ok:
        move.l d1,(a4)+
        move.l d3,(a4)+
        move.l d4,(a4)+
        addq.l #1,d7
        cmp.l #3,d7
        blt .pair
        rts
