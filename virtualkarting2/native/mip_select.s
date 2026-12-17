mip_select:
        move.l d7,d2
        bpl .x
        neg.l d2
.x:
        move.l d6,d3
        bpl .y
        neg.l d3
.y:
        lsl.l #7,d3
        cmp.l d3,d2
        bhs .max
        move.l d3,d2
.max:
        tst.l d4
        bne .low
        lsr.l #1,d2
.low:
        cmp.b #2,mip_enabled
        beq .extra
        moveq #0,d3
        cmp.l #$10000,d2
        blo .selected
        moveq #1,d3
        cmp.l #$20000,d2
        blo .selected
        moveq #2,d3
        bra .selected
.extra:
        moveq #0,d3
        cmp.l #43691,d2
        blo .selected
        moveq #1,d3
        cmp.l #87382,d2
        blo .selected
        moveq #2,d3
        cmp.l #174763,d2
        blo .selected
        moveq #3,d3
        cmp.l #349526,d2
        blo .selected
        moveq #4,d3
.selected:
        rts
