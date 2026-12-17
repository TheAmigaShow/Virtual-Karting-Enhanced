; OS-cooperative original title and credits. Phase 6 title, 7 credits, 8 OTM publisher.
; Reuse embedded artwork; no game tick, records or preferences are changed.
presentation_init:
        clr.l presentation_elapsed
        clr.l presentation_return_phase
        clr.b presentation_decoded
        move.l #-1,presentation_last_row
        move.l #8,session_phase
        rts
presentation_open_title:
        move.l #5,presentation_return_phase
        clr.l presentation_elapsed
        move.l #-1,session_menu_drawn
        move.l #6,session_phase
        moveq #0,d6
        rts
presentation_open_credits:
        move.l #5,presentation_return_phase
        clr.l presentation_elapsed
        clr.l presentation_row
        move.l #-1,presentation_last_row
        move.l #-1,session_menu_drawn
        move.l #7,session_phase
        moveq #0,d6
        rts
presentation_update:
        cmp.b #$37,d6            ; M / second joystick button: main menu.
        bne .confirm
        clr.l presentation_return_phase
        bra .return_menu
.confirm:
        cmp.b #$44,d6            ; Return / fire: skip or return to Options.
        beq .back
        cmp.b #$40,d6            ; Space: same.
        beq .back
        cmp.l #8,session_phase
        beq .publisher
        cmp.l #7,session_phase
        beq .credits
        moveq #5,d0
        bsr session_choose_palette
        cmp.l #6,session_menu_drawn
        beq .title_time
        bsr presentation_title_draw
        move.l #6,session_menu_drawn
.title_time:
        move.l live_due_ticks,d0
        add.l d0,presentation_elapsed
        cmp.l #250,presentation_elapsed
        bhs .back
        bra .done
.publisher:
        moveq #7,d0
        bsr session_choose_palette
        cmp.l #8,session_menu_drawn
        beq .publisher_time
        bsr presentation_title_draw
        move.l #8,session_menu_drawn
.publisher_time:
        move.l live_due_ticks,d0
        add.l d0,presentation_elapsed
        cmp.l #100,presentation_elapsed
        blo .done
        bra .publisher_next
.credits:
        tst.b presentation_decoded
        bne .ready
        bsr presentation_decode
.ready:
        moveq #6,d0
        bsr session_choose_palette
        cmp.b #$4c,d6
        bne .down
        sub.l #24,presentation_row
        bpl .manual
        clr.l presentation_row
        bra .manual
.down:
        cmp.b #$4d,d6
        bne .auto
        add.l #24,presentation_row
.manual:
        clr.l presentation_elapsed
        bra .clamp
.auto:
        move.l live_due_ticks,d0
        add.l presentation_elapsed,d0
.step:
        cmp.l #3,d0
        blo .remainder
        subq.l #3,d0
        addq.l #1,presentation_row
        bra .step
.remainder:
        move.l d0,presentation_elapsed
.clamp:
        cmp.l #1334,presentation_row ; 1524 - 190 visible source rows.
        bls .draw
        move.l #1334,presentation_row
.draw:
        move.l presentation_row,d0
        cmp.l presentation_last_row,d0
        beq .done
        move.l d0,presentation_last_row
        bsr presentation_credits_draw
        bra .done
.back:
        cmp.l #8,session_phase
        beq .publisher_next
.return_menu:
        move.l presentation_return_phase,session_phase
        move.l #-1,session_menu_drawn
        clr.l driving_keys
        clr.l live_due_ticks
        clr.l clock_accum
        ; Re-enter the ordinary menu path without forwarding the confirm key.
        bra session_prepare
.publisher_next:
        move.l #6,session_phase
        clr.l presentation_elapsed
        move.l #-1,session_menu_drawn
        clr.l live_due_ticks
        clr.l clock_accum
        bra session_prepare
.done:
        moveq #1,d0
        rts

presentation_title_draw:
        lea snapshot_h12+$fe00,a0
        lea presentation_title_remap,a3
        cmp.l #8,session_phase
        bne .source_ready
        lea snapshot_h12,a0
        lea presentation_identity,a3
.source_ready:
        lea chunky,a1
        move.w #7999,d7
.byte:
        moveq #7,d6
.pixel:
        move.l a0,a2
        moveq #0,d0
        moveq #0,d1
.plane:
        move.b (a2),d2
        btst d6,d2
        beq .zero
        bset d1,d0
.zero:
        lea 8000(a2),a2
        addq.l #1,d1
        cmp.l #8,d1
        blt .plane
        move.b (a3,d0.l),(a1)+
        dbra d6,.pixel
        addq.l #1,a0
        dbra d7,.byte
        cmp.l #8,session_phase
        beq .picture_done
        lea presentation_enhanced,a0
        lea chunky+157*320+94,a1
        moveq #24,d7
.overlay_row:
        move.w #193,d6
.overlay_pixel:
        move.w (a0)+,d0
        bpl .transparent
        move.b d0,(a1)
.transparent:
        addq.l #1,a1
        dbra d6,.overlay_pixel
        lea 126(a1),a1
        dbra d7,.overlay_row
.picture_done:
        rts

presentation_decode:
        movem.l d0-d7/a0-a6,-(sp)
        ; The original decoder modifies its input header. Use the display
        ; scratch while entering credits, leaving the embedded bank immutable.
        lea snapshot_h14,a0
        lea chunky,a1
        move.w #4220,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        move.l sp,presentation_saved_sp
        move.l snapshot_h20+8,presentation_old_soft
        lea presentation_soft_end-4,a0
        move.l #presentation_decoded_return,(a0)
        move.l a0,snapshot_h20+8
        lea chunky,a0
        lea presentation_credits_data,a1
        jmp presentation_original_decoder
presentation_decoded_return:
        move.l presentation_saved_sp,sp
        move.l presentation_old_soft,snapshot_h20+8
        st presentation_decoded
        movem.l (sp)+,d0-d7/a0-a6
        rts

presentation_credits_draw:
        move.l presentation_row,d0
        mulu.l #40,d0
        lea presentation_credits_data,a0
        adda.l d0,a0
        lea chunky,a1
        lea presentation_bits,a2
        move.w #7599,d7         ; 190 rows, 40 source bytes each.
.byte:
        moveq #0,d0
        move.b (a0)+,d0
        lsl.l #3,d0
        lea (a2,d0.l),a3
        move.l (a3)+,(a1)+
        move.l (a3),(a1)+
        dbra d7,.byte
        move.w #799,d0          ; Ten black footer rows.
.clear:
        clr.l (a1)+
        dbra d0,.clear
        lea presentation_credits_help,a0
        move.l #192*320+16,d0
        bsr session_text
        rts
presentation_credits_help: dc.b 'RETURN/FIRE BACK  UP/DOWN SCROLL  ESC QUIT',0
        even
        dc.b 'VKPT'
        dc.l presentation_init,presentation_open_title,presentation_open_credits
        dc.l presentation_update,presentation_title_draw,presentation_credits_draw
        dc.l presentation_row,presentation_elapsed,presentation_return_phase
        dc.l presentation_credits_data,presentation_decoded,quit_state
        dc.l snapshot_h12,snapshot_h14,session_palette_ptr,session_option
        dc.l presentation_last_row
        include 'build/presentation_decoder.i'
        section presentation_assets,data
presentation_identity: incbin 'build/presentation-identity.bin'
presentation_bits: incbin 'build/presentation-bits.bin'
presentation_enhanced: incbin 'build/presentation-enhanced.bin'
presentation_title_remap: incbin 'build/presentation-title-remap.bin'
presentation_title_palette:
        ifd LIVE_RACE
        incbin 'build/presentation-title.copper'
        else
        incbin 'build/presentation-title.rgb32'
        endif
presentation_credits_palette:
        ifd LIVE_RACE
        incbin 'build/presentation-credits.copper'
        else
        incbin 'build/presentation-credits.rgb32'
        endif
presentation_publisher_palette:
        ifd LIVE_RACE
        incbin 'build/presentation-publisher.copper'
        else
        incbin 'build/presentation-publisher.rgb32'
        endif
        section presentation_workspace,bss
presentation_elapsed: ds.l 1
presentation_return_phase: ds.l 1
presentation_row: ds.l 1
presentation_last_row: ds.l 1
presentation_saved_sp: ds.l 1
presentation_old_soft: ds.l 1
presentation_decoded: ds.b 1
        even
presentation_soft: ds.b 4096
presentation_soft_end:
presentation_credits_data: ds.b 60960
        section code,code
