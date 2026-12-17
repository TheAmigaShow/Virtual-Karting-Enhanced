; Standard digital joystick on Amiga port 2. Reserve via gameport.device,
; then read JOY1DAT/CIAA only. Optional button 2 owns its potgo.resource bits.
; No CIA writes, serial-pad probing, async I/O or per-frame OS calls.
joystick_open:
        movem.l d2-d7/a2-a6,-(sp)
        clr.l joystick_keys
        clr.l joystick_raw
        clr.l joystick_previous
        clr.b joystick_seen
        move.l 4.w,a6
        move.l #-1,joystick_status
        jsr -666(a6)
        move.l d0,joystick_port
        beq .failed
        move.l d0,a0
        moveq #48,d0
        jsr -654(a6)
        move.l d0,joystick_io
        beq .failed
        move.l d0,a1
        lea joystick_device,a0
        moveq #1,d0
        moveq #0,d1
        jsr -444(a6)
        tst.l d0
        bne .failed
        st joystick_opened
        jsr -132(a6)                 ; Forbid: ASK/SET allocation transaction
        move.l joystick_io,a1
        move.w #10,28(a1)
        move.l #1,36(a1)
        move.l #joystick_type,40(a1)
        jsr -456(a6)
        tst.l d0
        bne .unavailable
        tst.b joystick_type
        bne .unavailable
        move.b #3,joystick_type      ; GPCT_ABSJOYSTICK
        move.l joystick_io,a1
        move.w #11,28(a1)
        jsr -456(a6)
        tst.l d0
        bne .unavailable
        st joystick_owned
        jsr -138(a6)                 ; Permit
        ; Pin 9 (button 2) is optional. Never borrow already-owned POTGO bits.
        lea joystick_resource,a1
        jsr -498(a6)                 ; OpenResource
        move.l d0,joystick_potbase
        beq .ready
        move.l d0,a6
        move.l #$c000,d0
        jsr -6(a6)                   ; AllocPotBits
        and.l #$c000,d0
        cmp.l #$c000,d0
        beq .pot_owned
        tst.l d0
        beq .no_pot
        jsr -12(a6)                  ; Free only a partial successful allocation
.no_pot:
        clr.l joystick_potbase
        bra .ready
.pot_owned:
        move.w $dff016,d0
        and.w #$c000,d0
        move.w d0,joystick_old_pot
        move.l #$c000,d0
        move.l #$c000,d1
        jsr -18(a6)                  ; Pin 9 high for button sensing; masked write
        st joystick_second
.ready:
        move.l #1,joystick_backend
        move.l #1,joystick_status
        bra .done
.unavailable:
        jsr -138(a6)
        move.l #-2,joystick_status
.failed:
        bsr joystick_close
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
joystick_close:
        movem.l d2-d7/a2-a6,-(sp)
        tst.b joystick_second
        beq .release
        move.l joystick_potbase,a6
        moveq #0,d0
        move.w joystick_old_pot,d0
        move.l #$c000,d1
        jsr -18(a6)
        move.l #$c000,d0
        jsr -12(a6)
        clr.b joystick_second
.release:
        clr.l joystick_potbase
        move.l 4.w,a6
        tst.b joystick_owned
        beq .device
        clr.b joystick_type
        move.l joystick_io,a1
        move.w #11,28(a1)
        move.l #1,36(a1)
        move.l #joystick_type,40(a1)
        jsr -456(a6)
        clr.b joystick_owned
.device:
        tst.b joystick_opened
        beq .request
        move.l joystick_io,a1
        jsr -450(a6)
        clr.b joystick_opened
.request:
        move.l joystick_io,d0
        beq .port
        move.l d0,a0
        jsr -660(a6)
        clr.l joystick_io
.port:
        move.l joystick_port,d0
        beq .done
        move.l d0,a0
        jsr -672(a6)
        clr.l joystick_port
.done:
        clr.l joystick_backend
        clr.l joystick_raw
        clr.l joystick_keys
        clr.l joystick_previous
        clr.b joystick_seen
        movem.l (sp)+,d2-d7/a2-a6
        rts
; d0 = direction bits 0..3, fire bit 22, second button bit 23.
joystick_poll:
        addq.l #1,joystick_polls
        moveq #0,d0
        tst.l joystick_backend
        beq .done
        moveq #0,d1
        move.w $dff00c,d1            ; JOY1DAT, not the mouse's JOY0DAT
        btst #1,d1
        beq .left
        bset #0,d0
.left:
        btst #9,d1
        beq .vertical
        bset #1,d0
.vertical:
        move.l d2,-(sp)
        move.w d1,d2
        lsr.w #1,d2
        eor.w d2,d1
        move.l (sp)+,d2
        btst #0,d1                   ; bit 0 XOR bit 1 = down
        beq .up
        bset #2,d0
.up:
        btst #8,d1                   ; bit 8 XOR bit 9 = up
        beq .fire
        bset #3,d0
.fire:
        btst #7,$bfe001              ; CIAA /FIR1, active low
        bne .second
        bset #22,d0
.second:
        tst.b joystick_second
        beq .done
        move.w $dff016,d1            ; POTINP pin 9 only when we own its bits
        btst #14,d1
        bne .done
        bset #23,d0
.done:
        move.l d0,joystick_raw
        rts
joystick_update:
        movem.l d0-d7/a0-a6,-(sp)
        bsr joystick_poll
        bsr joystick_map
        movem.l (sp)+,d0-d7/a0-a6
        rts
; d0 raw state -> independent driving flags and one edge-triggered UI event.
joystick_map:
        move.l d0,d2
        or.l d0,joystick_history
        move.l joystick_previous,d1
        not.l d1
        and.l d0,d1                  ; newly pressed bits
        move.l d0,joystick_previous
        tst.b joystick_seen
        bne .seen
        st joystick_seen
        moveq #0,d1                  ; held-at-open buttons must be released
.seen:
        clr.l joystick_keys
        cmp.l #3,session_phase
        bne .menus
        tst.b flyover_active
        bne .confirm
        move.l d2,d0
        and.l #$00400008,d0
        sne joystick_keys
        move.l d2,d0
        and.l #$00800004,d0
        sne joystick_keys+1
        btst #1,d2
        sne joystick_keys+2
        btst #0,d2
        sne joystick_keys+3
        bra .done
.menus:
        btst #23,d1
        beq .directions
        moveq #$37,d0                ; second button returns to main menu
        bra .event
.directions:
        moveq #$4c,d0
        btst #3,d1
        bne .event
        moveq #$4d,d0
        btst #2,d1
        bne .event
        moveq #$4f,d0
        btst #1,d1
        bne .event
        moveq #$4e,d0
        btst #0,d1
        bne .event
.confirm:
        btst #22,d1
        beq .done
        moveq #$44,d0
.event:
        tst.b session_event          ; an already queued keyboard event wins
        bne .done
        move.b d0,session_event
        addq.l #1,joystick_events
.done:
        rts
joystick_write_status:
        lea joystick_report,a0
        move.l joystick_status,(a0)+
        move.l joystick_polls,(a0)+
        move.l joystick_events,(a0)+
        move.l joystick_history,(a0)+
        move.l joystick_backend,(a0)+
        move.l joystick_potbase,(a0)+
        move.l joystick_io,(a0)+
        move.l joystick_port,(a0)+
        move.l #joystick_report_name,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .done
        move.l d0,d7
        move.l d0,d1
        move.l #joystick_report,d2
        moveq #32,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.done:
        rts
        dc.b 'VKJY'
        dc.l joystick_open,joystick_close,joystick_update,joystick_map
        dc.l joystick_poll,joystick_keys,joystick_raw,joystick_backend
        dc.l joystick_status,joystick_polls,joystick_events,joystick_history
        dc.l joystick_io,joystick_owned,joystick_second,joystick_potbase
        dc.l tab_input_code,session_input,driving_keys,tab_state
joystick_port: dc.l 0
joystick_io: dc.l 0
joystick_potbase: dc.l 0
joystick_backend: dc.l 0
joystick_status: dc.l 0
joystick_polls: dc.l 0
joystick_events: dc.l 0
joystick_history: dc.l 0
joystick_keys: dc.l 0
joystick_raw: dc.l 0
joystick_previous: dc.l 0
joystick_opened: dc.b 0
joystick_owned: dc.b 0
joystick_second: dc.b 0
joystick_seen: dc.b 0
joystick_type: dc.b 0
        even
joystick_old_pot: dc.w 0
joystick_device: dc.b 'gameport.device',0
joystick_resource: dc.b 'potgo.resource',0
joystick_report_name: dc.b 'PROGDIR:joystick-status.bin',0
        even
joystick_report: dcb.l 8,0
