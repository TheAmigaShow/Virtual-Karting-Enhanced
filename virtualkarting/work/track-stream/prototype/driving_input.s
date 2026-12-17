; Raw input.device event chain -> held driving controls.
; a0=InputEvent chain, a1=four bytes: throttle, brake, left, right.
; Arrow keys $4c/$4d/$4f/$4e; bit7 denotes release. Returns original chain d0.
; Preserves d1-d2/a0-a2; no hardware, allocation, or game-state writes.
        section code,code
        dc.l driving_input_code
 driving_input_code:
        movem.l d1-d2/a0-a2,-(sp)
        move.l a0,d0
.loop:
        cmpa.l #0,a0
        beq .done
        cmp.b #1,4(a0)
        bne .next
        moveq #0,d1
        move.w 6(a0),d1
        move.l d1,d2
        and.w #$ff7f,d1
        lea (a1),a2
        cmp.w #$4c,d1
        beq .key
        addq.l #1,a2
        cmp.w #$4d,d1
        beq .key
        addq.l #1,a2
        cmp.w #$4f,d1
        beq .key
        addq.l #1,a2
        cmp.w #$4e,d1
        bne .next
.key:
        btst #7,d2
        seq (a2)
.next:
        move.l (a0),a0
        bra .loop
.done:
        movem.l (sp)+,d1-d2/a0-a2
        rts
