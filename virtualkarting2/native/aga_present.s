; The Copper has loaded the plane pointers by line 8. DIW starts at 44.
; If WaitTOF resumed late, keep the old front buffer for another field.
aga_lock_blank:
.wait:
        jsr -270(a6)
.beam:
        move.l $dff004,d0
        and.l #$1ff00,d0
        cmp.l #8*256,d0
        blo.s .beam
        move.l a6,-(sp)
        move.l 4.w,a6
        jsr -120(a6)             ; Exec Disable, only for the commit
        move.l $dff004,d0
        and.l #$1ff00,d0
        cmp.l #8*256,d0
        blo.s .late
        cmp.l #23*256,d0
        blo.s .ready
.late:
        jsr -126(a6)
        move.l (sp)+,a6
        bra.s .wait
.ready:
        move.l (sp)+,a6
        rts
aga_unlock_blank:
        move.l a6,-(sp)
        move.l 4.w,a6
        jsr -126(a6)             ; Exec Enable
        move.l (sp)+,a6
        rts

aga_present:
        bsr aga_lock_blank
        tst.b session_palette_dirty
        bne.s .transition
        bsr.s .swap
        bra aga_unlock_blank
.transition:
        ; Stop next field at black before loading any new colours.
        move.w #$ffff,copper_gate
        bsr aga_unlock_blank
        bsr aga_lock_blank
        bsr aga_unlock_blank
        ; No bitplane DMA while hidden. Palette copy can span fields.
        bsr session_apply_aga_palette
        bsr.s .swap
        move.w #$0001,copper_gate
        jmp -270(a6)
.swap:
        move.l front_buffer(pc),d0
        move.l back_buffer(pc),front_buffer
        move.l d0,back_buffer
        bra set_planes
