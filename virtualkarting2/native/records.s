        include 'save.s'
; One best clean lap per circuit and class, shared by qualifying and racing.
record_address:
        moveq #0,d0
        move.b current_track,d0
        add.l d0,d0
        tst.b engine+$795f
        beq .slow
        addq.l #1,d0
.slow:
        lea best_times,a0
        lea (a0,d0.l*4),a0
        rts
collect_lap:
        cmp.l #3,session_phase
        bne .done
        tst.b flyover_active
        bne .done
        bsr record_address
        move.l engine+$7934,d0
        ble .done
        cmp.l (a0),d0
        bhs .done
        move.l d0,(a0)
.done:
        rts
