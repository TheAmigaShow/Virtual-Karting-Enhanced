; RTG startup preparation. All atlas bytes live in Fast RAM. Palette remapping
; is deferred to the masked copy, preserving source-index-zero transparency.
        section code,code
rtgv_player_open:
        movem.l d2-d7/a2-a6,-(sp)
        pea rtgv_player_atlas
        pea rtgv_layout
        jsr rtg_player_layout
        addq.l #8,sp
        tst.l d0
        beq .done
        move.l #$10001,d1           ; FAST | PUBLIC; prepare writes every byte
        move.l 4.w,a6
        jsr -684(a6)
        move.l d0,rtgv_player_pixels
        beq .done
        pea snapshot_h5
        move.l d0,-(sp)
        pea rtgv_player_atlas
        jsr rtg_player_prepare
        lea 12(sp),sp
        moveq #1,d0
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgv_player_close:
        movem.l d0-d1/a0-a1/a6,-(sp)
        move.l rtgv_player_pixels,d0
        beq .done
        move.l d0,a1
        move.l 4.w,a6
        jsr -690(a6)
        clr.l rtgv_player_pixels
.done:
        movem.l (sp)+,d0-d1/a0-a1/a6
        rts
; For the native-resolution scene compositor (not the temporary full-frame
; artwork presentation). Use original live controls, animation and visibility.
rtgv_player_draw:
        movem.l d2-d7/a2-a6,-(sp)
        move.l live_pairs+16,-(sp)
        move.l live_pairs+12,-(sp)
        move.l live_pairs+8,-(sp)
        move.l snapshot_main+$f19c,-(sp)
        move.l snapshot_main+$f198,-(sp)
        pea cockpit_lut
        move.l rtgv_player_pixels,-(sp)
        pea rtgv_player_atlas
        move.l rtgv_surface,-(sp)
        pea rtgv_layout
        jsr rtg_player_blit
        lea 40(sp),sp
        movem.l (sp)+,d2-d7/a2-a6
        rts
        section rtgv_player_state,bss
rtgv_player_pixels: ds.l 1
rtgv_player_atlas: ds.l 46
