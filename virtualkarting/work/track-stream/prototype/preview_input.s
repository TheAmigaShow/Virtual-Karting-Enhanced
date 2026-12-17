; OS-cooperative Tab/Esc handling for the standalone preview (Kickstart 2+).
; Joystick state remains separate from keyboard-held state.
preview_input_open:
        movem.l d2-d7/a2-a6,-(sp)
        clr.w tab_state
        clr.b quit_state
        ifd VK_DRIVING_INPUT
        clr.l driving_keys
        endif
        move.l $4.w,a6
        jsr -666(a6)
        move.l d0,input_port
        beq .done
        move.l d0,a0
        moveq #48,d0
        jsr -654(a6)
        move.l d0,input_io
        beq .done
        move.l d0,a1
        lea input_device(pc),a0
        moveq #0,d0
        moveq #0,d1
        jsr -444(a6)
        tst.l d0
        bne .done
        st input_opened
        move.l input_io(pc),a1
        move.w #9,28(a1)
        move.l #tab_handler,40(a1)
        jsr -456(a6)
        tst.l d0
        bne .done
        st input_added
.done:
        ifd NATIVE_SESSION
        bsr joystick_open
        endif
        movem.l (sp)+,d2-d7/a2-a6
        rts
preview_input_close:
        movem.l d2-d7/a2-a6,-(sp)
        ifd NATIVE_SESSION
        bsr joystick_close
        endif
        move.l $4.w,a6
        tst.b input_added
        beq .device
        move.l input_io(pc),a1
        move.w #10,28(a1)
        move.l #tab_handler,40(a1)
        jsr -456(a6)
.device:
        tst.b input_opened
        beq .request
        move.l input_io(pc),a1
        jsr -450(a6)
.request:
        move.l input_io(pc),d0
        beq .port
        move.l d0,a0
        jsr -660(a6)
.port:
        move.l input_port(pc),d0
        beq .done
        move.l d0,a0
        jsr -672(a6)
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
; a0 = event chain, a1 = handler data; preserve chain and nonvolatile registers.
tab_input_code:
        ifd VK_DRIVING_INPUT
        movem.l a0-a1,-(sp)
        lea driving_keys(pc),a1
        bsr driving_input_code
        movem.l (sp)+,a0-a1
        endif
        ifd NATIVE_SESSION
        movem.l d0-d2/a0-a2,-(sp)
        bsr session_input
        movem.l (sp)+,d0-d2/a0-a2
        endif
        move.l a0,d0
.loop:
        cmp.l #0,a0
        beq .done
        cmp.b #1,4(a0)
        bne .next
        cmp.w #$45,6(a0)
        bne .tab
        st 2(a1)
        bra .next
.tab:
        cmp.w #$c2,6(a0)
        bne .press
        clr.b 1(a1)
        bra .next
.press:
        cmp.w #$42,6(a0)
        bne .next
        tst.b 1(a1)
        bne .next
        st 1(a1)
        st (a1)
.next:
        ifd NATIVE_SESSION
        ; The native session owns keyboard input while its screen is active.
        ; Consume raw keys after updating controls so Workbench/CLI does not
        ; also react to Return, arrows, Tab or Escape behind the game.
        cmp.b #1,4(a0)
        bne .pass_event
        clr.b 4(a0)
.pass_event:
        endif
        move.l (a0),a0
        bra .loop
.done:
        rts
input_port: dc.l 0
input_io: dc.l 0
input_opened: dc.b 0
input_added: dc.b 0
tab_state: dc.b 0,0
quit_state: dc.b 0
        even
tab_handler:
        dc.l 0,0
        dc.b 2,100
        dc.l input_handler_name,tab_state,tab_input_code
input_device: dc.b 'input.device',0
input_handler_name: dc.b 'VK preview Tab',0
        even

        ifd VK_DRIVING_INPUT
        even
driving_keys: dc.b 0,0,0,0
        include 'driving_input.s'
        endif

        ifd NATIVE_SESSION
        include 'joystick_input.s'
session_input:
.loop:
        cmpa.l #0,a0
        beq .done
        cmp.b #1,4(a0)
        bne .next
        moveq #0,d1
        move.w 6(a0),d1
        move.l d1,d2
        and.l #127,d1
        lea session_key_held,a2
        btst #7,d2
        beq .press
        clr.b (a2,d1.l)
        bra .next
.press:
        tst.b (a2,d1.l)
        bne .next
        st (a2,d1.l)
        cmp.b #$40,d1
        bne .event
        moveq #$44,d1
.event:
        cmp.b #1,d1
        bne .resolution2
        clr.b resolution_requested
        bra .next
.resolution2:
        cmp.b #2,d1
        bne .resolution_done
        move.b #1,resolution_requested
        bra .next
.resolution_done:
        cmp.b #$57,d1
        beq .mip_toggle
        cmp.b #$24,d1
        bne .mip_done
.mip_toggle:
        addq.b #1,mip_enabled
        cmp.b #3,mip_enabled
        blo .mip_notice
        clr.b mip_enabled
.mip_notice:
        move.w #100,mip_notice_frames
        bra .next
.mip_done:
        ; Queue only actions handled by the session. Unrelated keyboard events
        ; must not displace a joystick action sampled in the same frame.
        cmp.b #$4c,d1
        blo .action
        cmp.b #$4f,d1
        bls .accepted
.action:
        cmp.b #$44,d1
        beq .accepted
        cmp.b #$37,d1
        beq .accepted
        cmp.b #$13,d1
        beq .accepted
        cmp.b #$31,d1
        beq .accepted
        cmp.b #$32,d1
        bne .next
.accepted:
        move.b d1,session_event
.next:
        move.l (a0),a0
        bra .loop
.done:
        rts
        endif
