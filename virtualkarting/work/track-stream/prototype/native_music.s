; Original MODs via Frank Wille's ptplayer 6.4, with OS-owned audio and CIA.
; Owners 0..2 menu tunes, 3 qualifying flyover, 4 race flyover, 5 SFX, 6 silent.
; The snapshot's hunk 9 is byte-identical to the original five-module bank.
MUSIC_BUFFER_SIZE equ 39336
session_sound_open:
        movem.l d2-d7/a2-a6,-(sp)
        move.l #-1,music_owner
        move.l #-1,music_status
        moveq #0,d0
        move.b $bfe001,d0
        and.b #2,d0
        move.b d0,music_old_filter
        move.l 4.w,a6
        move.l #MUSIC_BUFFER_SIZE,d0
        moveq #2,d1
        jsr -198(a6)
        move.l d0,music_buffer
        bsr session_sound_update
        movem.l (sp)+,d2-d7/a2-a6
        rts
session_sound_choose:
        cmp.l #3,session_phase
        bne .not_live
        moveq #5,d0
        tst.b flyover_active
        beq .done
        moveq #3,d0
        add.l session_mode,d0
        rts
.not_live:
        moveq #6,d0
        cmp.l #4,session_phase
        beq .done
        move.l music_menu_index,d0
        cmp.l #3,music_owner
        blt .done
        addq.l #1,d0
        cmp.l #3,d0
        blt .store
        moveq #0,d0
.store:
        move.l d0,music_menu_index
.done:
        rts
session_sound_update:
        movem.l d2-d7/a2-a6,-(sp)
        bsr session_sound_choose
        move.l d0,d7
        cmp.l music_owner,d7
        beq .steady
        cmp.l #5,music_owner
        bne .not_effects
        bsr native_audio_close
.not_effects:
        tst.b music_installed
        beq .switch
        lea $dff000,a6
        jsr _mt_end
        addq.l #1,music_stops
        cmp.l #5,d7
        blt .switch
        jsr _mt_remove
        clr.b music_installed
.switch:
        move.l d7,music_owner
        cmp.l #5,d7
        bne .music
        bsr native_audio_open
        bra .steady
.music:
        bgt .done
        tst.l music_buffer
        beq .failed
        tst.b music_installed
        bne .init
        jsr _mt_install
        tst.l d0
        beq .failed
        st music_installed
        addq.l #1,music_installs
.init:
        move.l d7,d0
        lsl.l #3,d0
        lea music_modules,a2
        adda.l d0,a2
        move.l (a2),a0
        move.l music_buffer,a1
        move.l 4(a2),d0
        bsr session_copy_bytes
        lea $dff000,a6
        move.l music_buffer,a0
        suba.l a1,a1
        moveq #0,d0
        jsr _mt_init
        st _mt_Enable
        move.l #1,music_status
        addq.l #1,music_starts
        move.l music_history,d0
        bset d7,d0
        move.l d0,music_history
        bra .done
.failed:
        move.l #-1,music_status
        addq.l #1,music_failures
        bra .done
.steady:
        cmp.l #5,d7
        bne .done
        bsr native_audio_update
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
session_sound_close:
        movem.l d2-d7/a2-a6,-(sp)
        bsr native_audio_close
        tst.b music_installed
        beq .free
        lea $dff000,a6
        jsr _mt_end
        addq.l #1,music_stops
        jsr _mt_remove
        clr.b music_installed
.free:
        move.l music_buffer,d0
        beq .done
        move.l d0,a1
        move.l #MUSIC_BUFFER_SIZE,d0
        move.l 4.w,a6
        jsr -210(a6)
        clr.l music_buffer
.done:
        tst.b music_old_filter
        beq .filter_on
        bset #1,$bfe001
        bra .closed
.filter_on:
        bclr #1,$bfe001
.closed:
        move.l #6,music_owner
        movem.l (sp)+,d2-d7/a2-a6
        rts
        dc.b 'VKMU'
        dc.l session_sound_open,session_sound_update,session_sound_close
        dc.l music_owner,music_status,music_buffer,music_installed
        dc.l music_starts,music_stops,music_history,music_failures
        dc.l _mt_install,_mt_init,_mt_end,_mt_remove,_mt_Enable
music_modules:
        dc.l snapshot_h9+$18b34,34472
        dc.l snapshot_h9+$211dc,39336
        dc.l snapshot_h9+$f88a,37546
        dc.l snapshot_h9,28000
        dc.l snapshot_h9+$6d60,35626
session_write_music_status:
        lea music_report,a0
        move.l music_status,(a0)+
        move.l music_starts,(a0)+
        move.l music_stops,(a0)+
        move.l music_history,(a0)+
        move.l music_installs,(a0)+
        move.l music_failures,(a0)+
        move.l music_owner,(a0)+
        move.l music_buffer,(a0)+
        move.l #music_report_name,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .done
        move.l d0,d7
        move.l d0,d1
        move.l #music_report,d2
        moveq #32,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.done:
        rts
music_report: dcb.l 8,0
music_report_name: dc.b 'PROGDIR:music-status.bin',0
        even
        section music_workspace,bss
music_buffer: ds.l 1
music_owner: ds.l 1
music_menu_index: ds.l 1
music_status: ds.l 1
music_starts: ds.l 1
music_stops: ds.l 1
music_history: ds.l 1
music_installs: ds.l 1
music_failures: ds.l 1
music_installed: ds.b 1
music_old_filter: ds.b 1
        section code,code
OSCOMPAT equ 1
MINIMAL equ 1
        include 'vendor/ptplayer-aminet/ptplayer.asm'
        even
