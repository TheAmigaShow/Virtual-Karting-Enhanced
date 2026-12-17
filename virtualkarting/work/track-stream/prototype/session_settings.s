; Versioned local-folder preferences, separate from records. No disk I/O in
; rendering/ticks. Two alternating slots protect the last complete valid save.
; 40 bytes BE: VKST, version=1, generation, track/class/view/manual/resolution,
; rotate-XOR checksum of first 32 bytes, reserved=0. Reject wrong sizes/ranges.
        section code,code
settings_init:
        movem.l d0-d7/a0-a6,-(sp)
        clr.l settings_generation
        move.l #1,settings_slot
        clr.l settings_status
        bsr settings_defaults
        bsr settings_capture
        bsr settings_remember
        movem.l (sp)+,d0-d7/a0-a6
        rts
settings_defaults:
        move.l #1,session_track
        move.l #1,session_class
        clr.l session_view
        clr.l session_manual
        clr.b resolution_requested
        move.l #-1,session_menu_drawn
        rts
settings_capture:
        lea settings_buffer+12,a0
        move.l session_track,(a0)+
        move.l session_class,(a0)+
        move.l session_view,(a0)+
        move.l session_manual,(a0)+
        moveq #0,d0
        move.b resolution_requested,d0
        move.l d0,(a0)
        rts
settings_remember:
        lea settings_buffer+12,a0
        lea settings_previous,a1
        moveq #4,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        rts
settings_payload_valid:
        moveq #0,d0
        cmp.l #2,settings_buffer+12
        bhi .done
        lea settings_buffer+16,a0
        moveq #3,d1
.flag:
        cmp.l #1,(a0)+
        bhi .done
        dbra d1,.flag
        moveq #1,d0
.done:
        rts
settings_load:
        movem.l d0-d7/a0-a6,-(sp)
        moveq #0,d6
.slot:
        lea settings_names,a0
        move.l (a0,d6.l*4),d1
        move.l #1005,d2
        jsr -30(a6)
        tst.l d0
        beq .next
        move.l d0,d7
        move.l d0,d1
        move.l #settings_buffer,d2
        moveq #41,d3
        jsr -42(a6)
        move.l d0,d5
        move.l d7,d1
        jsr -36(a6)
        tst.l d0
        beq .next
        cmp.l #40,d5
        bne .next
        cmp.l #'VKST',settings_buffer
        bne .next
        cmp.l #1,settings_buffer+4
        bne .next
        tst.l settings_buffer+36
        bne .next
        bsr settings_payload_valid
        tst.l d0
        beq .next
        bsr settings_checksum
        cmp.l settings_buffer+32,d0
        bne .next
        move.l settings_buffer+8,d0
        beq .next
        cmp.l settings_generation,d0
        bls .next
        move.l d0,settings_generation
        move.l d6,settings_slot
        lea settings_buffer+12,a0
        move.l (a0)+,session_track
        move.l (a0)+,session_class
        move.l (a0)+,session_view
        move.l (a0)+,session_manual
        move.l (a0),d0
        move.b d0,resolution_requested
        bsr settings_remember
        move.l #-1,session_menu_drawn
.next:
        addq.l #1,d6
        cmp.l #2,d6
        blt .slot
        movem.l (sp)+,d0-d7/a0-a6
        rts
settings_save:
        movem.l d0-d7/a0-a6,-(sp)
        bsr settings_capture
        lea settings_buffer+12,a0
        lea settings_previous,a1
        moveq #4,d0
.compare:
        cmpm.l (a0)+,(a1)+
        bne .changed
        dbra d0,.compare
        bra .done
.changed:
        bsr settings_payload_valid
        tst.l d0
        beq .failed
        move.l #'VKST',settings_buffer
        move.l #1,settings_buffer+4
        move.l settings_generation,d0
        addq.l #1,d0
        beq .failed              ; Do not wrap/overwrite the latest slot.
        move.l d0,settings_buffer+8
        clr.l settings_buffer+36
        bsr settings_checksum
        move.l d0,settings_buffer+32
        move.l settings_slot,d6
        eor.l #1,d6
        lea settings_names,a0
        move.l (a0,d6.l*4),d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .failed
        move.l d0,d7
        move.l d0,d1
        move.l #settings_buffer,d2
        moveq #40,d3
        jsr -48(a6)
        move.l d0,d5
        move.l d7,d1
        jsr -36(a6)
        tst.l d0
        beq .failed
        cmp.l #40,d5
        bne .failed
        move.l settings_buffer+8,settings_generation
        move.l d6,settings_slot
        bsr settings_remember
        move.l #1,settings_status
        bra .done
.failed:
        move.l #-1,settings_status
        move.l #settings_error,d1
        jsr -948(a6)
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
settings_checksum:
        lea settings_buffer,a0
        move.l #$9e3779b9,d0
        moveq #7,d1
.long:
        rol.l #5,d0
        move.l (a0)+,d2
        eor.l d2,d0
        dbra d1,.long
        rts
        dc.b 'VKSG'
        dc.l settings_init,settings_load,settings_save,settings_defaults
        dc.l session_track,session_class,session_view,session_manual
        dc.l resolution_requested,settings_generation,settings_slot,settings_status
        dc.l settings_previous,settings_buffer
settings_names: dc.l settings_name0,settings_name1
settings_name0: dc.b 'PROGDIR:vk-settings.0',0
settings_name1: dc.b 'PROGDIR:vk-settings.1',0
settings_error: dc.b 'Virtual Karting: settings could not be saved.',10,0
        even
        section settings_workspace,bss
settings_generation: ds.l 1
settings_slot: ds.l 1
settings_status: ds.l 1
settings_previous: ds.l 5
settings_buffer: ds.b 42
        section code,code
