; VK2S v1. 88 bytes with 5 options, 12 best laps, checksum and reserved zero.
; Two alternating local files. No DOS calls in gameplay.
        section code,code
settings_init:
        movem.l d0-d7/a0-a6,-(sp)
        clr.l settings_generation
        move.l #1,settings_slot
        clr.l settings_status
        move.l #999999,d0
        lea best_times,a0
        moveq #11,d1
.init:
        move.l d0,(a0)+
        dbra d1,.init
        bsr settings_capture
        bsr settings_remember
        movem.l (sp)+,d0-d7/a0-a6
        rts
settings_capture:
        lea settings_buffer+12,a0
        move.l track_choice,(a0)+
        move.l kart_class,(a0)+
        moveq #0,d0
        move.b resolution_requested,d0
        move.l d0,(a0)+
        move.b mip_enabled,d0
        move.l d0,(a0)+
        move.b sound_choice,d0
        move.l d0,(a0)+
        lea best_times,a1
        moveq #11,d0
.copy:
        move.l (a1)+,(a0)+
        dbra d0,.copy
        rts
settings_remember:
        lea settings_buffer+12,a0
        lea settings_previous,a1
        moveq #16,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        rts
settings_payload_valid:
        moveq #0,d0
        cmp.l #5,settings_buffer+12
        bhi .done
        cmp.l #1,settings_buffer+16
        bhi .done
        cmp.l #1,settings_buffer+20
        bhi .done
        cmp.l #2,settings_buffer+24
        bhi .done
        cmp.l #6,settings_buffer+28
        bhi .done
        lea settings_buffer+32,a0
        moveq #11,d1
.times:
        tst.l (a0)
        beq .done
        cmp.l #999999,(a0)+
        bhi .done
        dbra d1,.times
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
        moveq #89,d3
        jsr -42(a6)
        move.l d0,d5
        move.l d7,d1
        jsr -36(a6)
        tst.l d0
        beq .next
        cmp.l #88,d5
        bne .next
        cmp.l #'VK2S',settings_buffer
        bne .next
        cmp.l #1,settings_buffer+4
        bne .next
        tst.l settings_buffer+84
        bne .next
        bsr settings_payload_valid
        tst.l d0
        beq .next
        bsr settings_checksum
        cmp.l settings_buffer+80,d0
        bne .next
        move.l settings_buffer+8,d0
        beq .next
        cmp.l settings_generation,d0
        bls .next
        move.l d0,settings_generation
        move.l d6,settings_slot
        lea settings_buffer+12,a0
        move.l (a0)+,track_choice
        move.l (a0)+,kart_class
        move.l (a0)+,d0
        move.b d0,resolution_requested
        move.l (a0)+,d0
        move.b d0,mip_enabled
        move.l (a0)+,d0
        move.b d0,sound_choice
        lea best_times,a1
        moveq #11,d0
.restore:
        move.l (a0)+,(a1)+
        dbra d0,.restore
        bsr settings_remember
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
        moveq #16,d0
.compare:
        cmpm.l (a0)+,(a1)+
        bne .changed
        dbra d0,.compare
        bra .done
.changed:
        bsr settings_payload_valid
        tst.l d0
        beq .failed
        move.l #'VK2S',settings_buffer
        move.l #1,settings_buffer+4
        move.l settings_generation,d0
        addq.l #1,d0
        beq .failed              ; Do not wrap/overwrite the latest slot.
        move.l d0,settings_buffer+8
        clr.l settings_buffer+84
        bsr settings_checksum
        move.l d0,settings_buffer+80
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
        moveq #88,d3
        jsr -48(a6)
        move.l d0,d5
        move.l d7,d1
        jsr -36(a6)
        tst.l d0
        beq .failed
        cmp.l #88,d5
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
        moveq #19,d1
.long:
        rol.l #5,d0
        move.l (a0)+,d2
        eor.l d2,d0
        dbra d1,.long
        rts
        dc.b 'V2SV'
        dc.l settings_init,settings_load,settings_save,best_times,settings_status
        dc.l settings_generation,settings_slot,settings_buffer,sound_choice
settings_names: dc.l settings_name0,settings_name1
settings_name0: dc.b 'PROGDIR:VK2-Profile.0',0
settings_name1: dc.b 'PROGDIR:VK2-Profile.1',0
settings_error: dc.b 'Virtual Karting II settings and lap records could not be saved.',10,0
        even
best_times:
        dcb.l 12,999999
        section settings_workspace,bss
settings_generation: ds.l 1
settings_slot: ds.l 1
settings_status: ds.l 1
settings_previous: ds.l 17
settings_buffer: ds.b 90
        even
        section code,code
