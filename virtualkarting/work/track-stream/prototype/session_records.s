; Native record persistence. No file calls from the renderer or tick loop.
; Two alternating 88-byte slots keep the last valid save during partial writes.
; Layout: VKR1, unsigned generation, 18 original record longs, checksum, reserved.
; Records: qualifying / race lap / race total; each track has 100cc then 125cc.
session_records_init:
        movem.l d0-d1/a0,-(sp)
        lea snapshot_main+$3668,a0
        moveq #17,d0
.clear:
        move.l #$f0000,(a0)+       ; Original unset-record value, not captured PBs.
        dbra d0,.clear
        clr.l records_generation
        move.l #1,records_slot
        clr.l records_dirty
        clr.l records_status
        movem.l (sp)+,d0-d1/a0
        rts
session_records_index:
        move.l session_track,d0
        add.l d0,d0
        add.l session_class,d0
        rts
session_records_collect:
        movem.l d0-d2/a0,-(sp)
        cmp.l #3,session_phase
        blt .done
        cmp.l #4,session_phase
        bgt .done
        tst.b flyover_active
        bne .done
        bsr session_records_index
        lea snapshot_main+$3680,a0
        tst.l session_mode
        bne .race
        lea snapshot_main+$3668,a0
.race:
        lea (a0,d0.l*4),a0
        move.l snapshot_main+$7604,d1
        bsr .improve
        tst.l session_mode
        beq .done
        cmp.l #5,snapshot_main+$75f0
        blt .done
        lea 24(a0),a0
        move.l snapshot_main+$7608,d1
        bsr .improve
.done:
        movem.l (sp)+,d0-d2/a0
        rts
.improve:
        tst.l d1
        ble .keep
        cmp.l (a0),d1
        bhs .keep
        move.l d1,(a0)
        move.l #1,records_dirty
.keep:
        rts

; a6 is dos.library. Validate complete files before changing any engine state.
session_records_load:
        movem.l d2-d7/a2-a6,-(sp)
        moveq #0,d6
.slot:
        lea records_names,a0
        move.l (a0,d6.l*4),d1
        move.l #1005,d2
        jsr -30(a6)
        tst.l d0
        beq .next
        move.l d0,d7
        move.l d0,d1
        move.l #records_buffer,d2
        moveq #89,d3              ; Reject both short and oversized files.
        jsr -42(a6)
        move.l d0,d5
        move.l d7,d1
        jsr -36(a6)
        cmp.l #88,d5
        bne .next
        cmp.l #'VKR1',records_buffer
        bne .next
        tst.l records_buffer+84
        bne .next
        lea records_buffer+8,a0
        moveq #17,d0
.validate:
        move.l (a0)+,d1
        beq .next
        cmp.l #$f0000,d1
        bhi .next
        dbra d0,.validate
        bsr records_checksum
        cmp.l records_buffer+80,d0
        bne .next
        move.l records_buffer+4,d0
        beq .next
        cmp.l records_generation,d0
        bls .next
        move.l d0,records_generation
        move.l d6,records_slot
        lea records_buffer+8,a0
        lea snapshot_main+$3668,a1
        moveq #17,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
.next:
        addq.l #1,d6
        cmp.l #2,d6
        blt .slot
        movem.l (sp)+,d2-d7/a2-a6
        rts

session_records_save:
        movem.l d2-d7/a2-a6,-(sp)
        tst.l records_dirty
        beq .done
        move.l #'VKR1',records_buffer
        move.l records_generation,d0
        addq.l #1,d0
        beq .failed              ; Never replace the newest slot on wraparound.
        move.l d0,records_buffer+4
        clr.l records_buffer+84
        lea snapshot_main+$3668,a0
        lea records_buffer+8,a1
        moveq #17,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        bsr records_checksum
        move.l d0,records_buffer+80
        move.l records_slot,d6
        eor.l #1,d6
        lea records_names,a0
        move.l (a0,d6.l*4),d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .failed
        move.l d0,d7
        move.l d0,d1
        move.l #records_buffer,d2
        moveq #88,d3
        jsr -48(a6)
        move.l d0,d5
        move.l d7,d1
        jsr -36(a6)
        tst.l d0
        beq .failed
        cmp.l #88,d5
        bne .failed
        move.l records_buffer+4,records_generation
        move.l d6,records_slot
        clr.l records_dirty
        move.l #1,records_status
        bra .done
.failed:
        move.l #-1,records_status
        move.l #records_error,d1
        jsr -948(a6)              ; PutStr, supported by required OS 2+.
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
records_checksum:
        ; Rotate/XOR over header, generation and payload detects damaged slots.
        lea records_buffer,a0
        move.l #$9e3779b9,d0
        moveq #19,d1
.long:
        rol.l #5,d0
        move.l (a0)+,d2
        eor.l d2,d0
        dbra d1,.long
        rts
        dc.b 'VKRC'
        dc.l session_records_init,session_records_collect
        dc.l session_records_load,session_records_save
        dc.l records_generation,records_slot,records_dirty,records_status
records_names: dc.l records_name0,records_name1
records_name0: dc.b 'PROGDIR:vk-records.0',0
records_name1: dc.b 'PROGDIR:vk-records.1',0
records_error: dc.b 'Virtual Karting: records could not be saved.',10,0
        even
        section records_workspace,bss
records_generation: ds.l 1
records_slot: ds.l 1
records_dirty: ds.l 1
records_status: ds.l 1
records_buffer: ds.b 90
        section code,code
