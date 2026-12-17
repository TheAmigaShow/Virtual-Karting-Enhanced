session_time:
        cmp.l #999999,d0
        blo .valid
        move.l #'--:-',(a1)+
        move.l #'-.--',(a1)+
        rts
.valid:
        move.l d0,d3
        divu.l #3000,d0
        move.l d0,d4
        mulu.l #3000,d4
        sub.l d4,d3
        bsr .two
        move.b #':',(a1)+
        move.l d3,d0
        divu.l #50,d0
        move.l d0,d4
        mulu.l #50,d4
        sub.l d4,d3
        bsr .two
        move.b #'.',(a1)+
        move.l d3,d0
        add.l d0,d0
.two:
        divu.w #10,d0
        move.w d0,d1
        add.b #'0',d1
        move.b d1,(a1)+
        swap d0
        add.b #'0',d0
        move.b d0,(a1)+
        rts
; a0 zero-terminated uppercase text, d0 pixel offset in 320x200 buffer.
session_text:
        movem.l d0-d7/a0-a4,-(sp)
        lea chunky,a1
        adda.l d0,a1
        move.l session_palette_id,d0
        lea session_white,a2
        move.b (a2,d0.l),d7
.char:
        moveq #0,d0
        move.b (a0)+,d0
        beq .done
        sub.l #32,d0
        lsl.l #3,d0
        lea session_font,a2
        adda.l d0,a2
        move.l a1,a3
        moveq #6,d1
.row:
        move.b (a2)+,d2
        move.l a3,a4
        moveq #4,d3
.pixel:
        add.b d2,d2
        bcc .clear
        move.b d7,(a4)
.clear:
        addq.l #1,a4
        dbra d3,.pixel
        lea 320(a3),a3
        dbra d1,.row
        addq.l #6,a1
        bra .char
.done:
        movem.l (sp)+,d0-d7/a0-a4
        rts
        include 'session_font.i'
        even
