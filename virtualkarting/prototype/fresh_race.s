; Fresh race state using the original reset/player/opponent routines.
; Assets are still provided by the relocated engine image. No OS takeover.
fresh_race_begin:
        movem.l d2-d7/a2-a6,-(sp)
        ; Legacy audio startup cleared all loop volumes. Its hardware writes
        ; are bypassed here; clear the proxies so qualifying cannot inherit
        ; opponent sound from the preceding race.
        clr.w live_hardware+$a8
        clr.w live_hardware+$b8
        clr.w live_hardware+$d8
        clr.l snapshot_h16
        lea snapshot_main+$6e82,a0
        bsr fresh_call
        lea snapshot_main+$7054,a0
        bsr fresh_call
        ifd NATIVE_SESSION
        bsr session_seed_qualifying
        else
        lea snapshot_main+$4cd4,a0
        bsr fresh_call
        endif
        lea snapshot_main+$53c0,a0
        bsr fresh_call
        ifd NATIVE_SESSION
        tst.l session_mode
        bne .race
        st snapshot_main+$7627
        clr.b snapshot_main+$57e8
.race:
        endif
        lea snapshot_main+$70bc,a0
        bsr fresh_call
        lea snapshot_main+$77de,a0
        bsr fresh_call
        st snapshot_main+$c7dc
        st snapshot_main+$7620
        ifd NATIVE_SESSION
        tst.l session_view
        seq snapshot_main+$c7dc
        tst.l session_manual
        seq snapshot_main+$7624
        endif
        lea snapshot_main+$8380,a0
        bsr fresh_call
        lea snapshot_h22+$1ea,a0
        bsr fresh_call
        movem.l (sp)+,d2-d7/a2-a6
        rts
fresh_call:
        movem.l d2-d7/a2-a6,-(sp)
        move.l sp,fresh_saved_sp
        move.l snapshot_h20+8,fresh_old_soft
        lea fresh_soft_end-4,a1
        move.l #fresh_return,(a1)
        move.l a1,snapshot_h20+8
        lea live_hardware+$1c9,sp
        jmp (a0)
fresh_return:
        move.l fresh_saved_sp,sp
        move.l fresh_old_soft,snapshot_h20+8
        movem.l (sp)+,d2-d7/a2-a6
        rts
fresh_hud_heads:
        lea snapshot_h21+$11dc,a0
        lea live_heads,a1
        moveq #7,d0
.loop:
        move.l (a0)+,d1
        bne .visible
        move.l #fresh_empty_sprite,d1
.visible:
        move.l d1,(a1)+
        dbra d0,.loop
        rts
        dc.b 'VKFR'
        dc.l fresh_race_begin,snapshot_main,snapshot_h16,live_heads
        section fresh_workspace,bss
fresh_saved_sp: ds.l 1
fresh_old_soft: ds.l 1
fresh_soft: ds.b 4096
fresh_soft_end:
fresh_empty_sprite: ds.b 16
        section code,code
