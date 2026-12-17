; Palette and pixels form one presentation transaction. Changing the palette
; while the old indexed frame is visible produces a false-colour flash.
; Prepare offscreen first, hide transitions with black, upload, then reveal.
; Stable gameplay frames add no waits or screen copies.
        section code,code
rtgv_transition_begin:
        movem.l d0-d2/a0-a2/a6,-(sp)
        clr.b rtgv_transition_hidden
        tst.b rtgv_palette_valid
        beq .hide
        move.l session_phase,d0
        cmp.l rtgv_displayed_phase,d0
        bne .hide
        cmp.l #3,d0
        bne .check_palette
        tst.b session_palette_dirty
        beq .done
.check_palette:
        move.l rtgv_pending_palette,a0
        lea rtgv_displayed_palette,a1
        move.w #769,d0
.compare:
        move.l (a0)+,d1
        cmp.l (a1)+,d1
        bne .hide
        dbra d0,.compare
        bra .done
.hide:
        move.l gfxbase,a6
        move.l rtg_screen,a0
        lea 44(a0),a0
        lea rtgv_black_palette,a1
        jsr -882(a6)
        jsr -270(a6)               ; WaitTOF: establish black before upload
        st rtgv_transition_hidden
.done:
        movem.l (sp)+,d0-d2/a0-a2/a6
        rts
rtgv_transition_finish:
        movem.l d0-d2/a0-a2/a6,-(sp)
        tst.b rtgv_transition_hidden
        beq .done
        move.l gfxbase,a6
        jsr -228(a6)               ; WaitBlit: any graphics.library work done
        jsr -270(a6)
        move.l rtg_screen,a0
        lea 44(a0),a0
        move.l rtgv_pending_palette,a1
        jsr -882(a6)
        move.l rtgv_pending_palette,a0
        lea rtgv_displayed_palette,a1
        move.w #769,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        move.l session_phase,rtgv_displayed_phase
        st rtgv_palette_valid
        clr.b rtgv_transition_hidden
.done:
        clr.b session_palette_dirty
        movem.l (sp)+,d0-d2/a0-a2/a6
        rts
        section rtgv_transition_data,data
rtgv_black_palette: dc.l $01000000
        dcb.l 769,0
        section rtgv_transition_state,bss
rtgv_transition_hidden: ds.l 1
rtgv_palette_valid: ds.l 1
rtgv_displayed_phase: ds.l 1
rtgv_displayed_palette: ds.l 770
