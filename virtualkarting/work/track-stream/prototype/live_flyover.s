; Opening track script, then exact mutable-state restoration and fresh race.
flyover_begin:
        movem.l d2-d7/a2-a6,-(sp)
        ; Save mutable sprite controls plus conservative original-state ranges.
        ; Excluded: Chip artwork/audio banks and Fast h6/h7 object/track images.
        lea snapshot_h24,a0
        lea flyover_backup_controls,a1
        move.l #(snapshot_chip_end-snapshot_h24)/4-1,d0
        bsr flyover_copy
        lea snapshot_fast,a0
        lea flyover_backup_prefix,a1
        move.l #(snapshot_h6-snapshot_fast)/4-1,d0
        bsr flyover_copy
        lea snapshot_h8,a0
        lea flyover_backup_tail,a1
        move.l #(snapshot_fast_end-snapshot_h8)/4-1,d0
        bsr flyover_copy
        lea snapshot_main+$6a4e,a0
        bsr flyover_call
        clr.l snapshot_main+$62d4
        move.l #snapshot_h17,snapshot_main+$62d8
        move.l #$737,snapshot_main+$62dc
        move.l snapshot_main+$7618,d0
        beq .track_ready
        move.l #snapshot_h17+$737,snapshot_main+$62d8
        move.l #$71f,snapshot_main+$62dc
        cmp.l #1,d0
        beq .track_ready
        move.l #snapshot_h17+$e56,snapshot_main+$62d8
        move.l #$7af,snapshot_main+$62dc
.track_ready:
        st snapshot_main+$7627
        clr.b snapshot_main+$57e8
        st snapshot_main+$87ed
        st snapshot_main+$c7dc
        clr.l snapshot_main+$c408
        clr.l snapshot_main+$9b50
        clr.b snapshot_main+$9b54
        clr.b snapshot_main+$7620
        clr.b snapshot_main+$7622
        move.l #39,snapshot_main+$8354
        move.l #500000,snapshot_main+$8360
        move.l #100000,snapshot_main+$836c
        st flyover_active
        lea snapshot_main+$6b10,a0
        bsr flyover_call
        movem.l (sp)+,d2-d7/a2-a6
        rts
flyover_tick:
        lea snapshot_main+$84ac,a0
        bsr flyover_call
        lea snapshot_main+$6b10,a0
        bsr flyover_call
        tst.b snapshot_main+$7622
        bne flyover_finish
        rts
flyover_finish:
        ; Restore the exact prelude-entry race state, including HUD/sprite data.
        ; One-time copies at phase boundaries only, never per displayed frame.
        lea flyover_backup_controls,a0
        lea snapshot_h24,a1
        move.l #(snapshot_chip_end-snapshot_h24)/4-1,d0
        bsr flyover_copy
        lea flyover_backup_prefix,a0
        lea snapshot_fast,a1
        move.l #(snapshot_h6-snapshot_fast)/4-1,d0
        bsr flyover_copy
        lea flyover_backup_tail,a0
        lea snapshot_h8,a1
        move.l #(snapshot_fast_end-snapshot_h8)/4-1,d0
        bsr flyover_copy
        clr.b flyover_active
        ifd FRESH_RACE
        bsr fresh_race_begin
        endif
.done:
        rts
flyover_copy:
        move.l (a0)+,(a1)+
        subq.l #1,d0
        bpl flyover_copy
        rts
flyover_call:
        movem.l d2-d7/a2-a6,-(sp)
        move.l sp,flyover_saved_sp
        move.l snapshot_h20+8,flyover_old_soft
        lea flyover_soft_end-4,a1
        move.l #flyover_return,(a1)
        move.l a1,snapshot_h20+8
        lea live_hardware+$1c9,sp
        jmp (a0)
flyover_return:
        move.l flyover_saved_sp,sp
        move.l flyover_old_soft,snapshot_h20+8
        movem.l (sp)+,d2-d7/a2-a6
        rts
        dc.b 'VKFO'
        dc.l flyover_active,flyover_tick,snapshot_main,flyover_begin,snapshot_chip,snapshot_chip_end,snapshot_fast_end
        section flyover_workspace,bss
flyover_active: ds.l 1
flyover_saved_sp: ds.l 1
flyover_old_soft: ds.l 1
flyover_soft: ds.b 1024
flyover_soft_end:
flyover_backup_controls: ds.b snapshot_chip_end-snapshot_h24
flyover_backup_prefix: ds.b snapshot_h6-snapshot_fast
flyover_backup_tail: ds.b snapshot_fast_end-snapshot_h8
        section code,code
