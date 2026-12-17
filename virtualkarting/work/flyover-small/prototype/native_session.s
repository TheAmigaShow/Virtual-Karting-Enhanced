; Original artwork/track resources with an OS-cooperative session controller.
; 0 main, 1 kart, 2 track, 3 live, 4 results, 5 options.
session_init:
        bsr session_records_init
        clr.l session_phase
        move.l #1,session_main_choice
        move.l #1,session_mode      ; 0 qualifying, 1 race
        clr.l session_view         ; 0 original 3D, 1 original 2D
        clr.l session_manual
        clr.l session_option
        move.l #1,session_track
        move.l #1,session_class
        move.l #-1,session_menu_drawn
        move.l #-1,session_palette_id
        ifd PERSIST_SETTINGS
        bsr settings_init
        endif
        ifd NATIVE_PRESENTATION
        bsr presentation_init
        endif
        rts
session_prepare:
        ; Caller preserves nonvolatile registers. Input flags consumed atomically.
        moveq #0,d6
        move.b session_event,d6
        clr.b session_event
        ifd NATIVE_PRESENTATION
        cmp.l #6,session_phase
        bge presentation_update
        endif
        cmp.b #$37,d6             ; M: selection
        bne .restart
        bsr session_records_collect
        tst.b flyover_active
        beq .menu
        bsr flyover_finish
.menu:
        clr.l session_phase
        clr.l driving_keys
.restart:
        cmp.l #5,session_phase
        beq .options
        cmp.l #3,session_phase
        blt .menus
        cmp.b #$13,d6             ; R: fresh restart, same track/class
        beq .reset
        cmp.b #$44,d6
        bne .live
        tst.b flyover_active
        beq .ended
        bsr flyover_finish
        bra .live
.ended:
        cmp.l #4,session_phase
        beq .reset
        tst.l session_mode
        bne .live
        ; Qualifying has no race timeout: Return ends the current session.
        move.l #3,snapshot_main+$761c
        st snapshot_main+$7622
        bsr session_after_frame
        bra .live
.reset:
        bsr session_records_collect
        tst.b flyover_active
        beq .reset_now
        bsr flyover_finish
.reset_now:
        bsr fresh_race_begin
        move.l #3,session_phase
        clr.l clock_accum
        clr.l live_due_ticks
.live:
        bsr session_manual_shift
        move.l #-1,session_menu_drawn
        moveq #4,d0
        bsr session_choose_palette
        cmp.l #4,session_phase
        bne .render_race
        moveq #1,d0              ; Keep the final rendered HUD/scene.
        rts
.render_race:
        moveq #0,d0
        rts
.menus:
        tst.l session_phase
        bne .selection
        lea session_main_choice,a2
        moveq #4,d2
        bsr session_menu_arrows
        cmp.b #$44,d6
        bne .draw
        move.l session_main_choice,d0
        cmp.l #2,d0
        beq .kart
        cmp.l #3,d0
        beq .open_options
        cmp.l #4,d0
        beq .track
        move.l d0,session_mode
        move.l #3,session_phase
        bsr session_load_track
        bsr fresh_race_begin
        bsr flyover_begin
        clr.l clock_accum
        clr.l live_due_ticks
        clr.l driving_keys
        bra .live
.kart:
        move.l #1,session_phase
        bra .draw
.track:
        move.l #2,session_phase
        bra .draw
.open_options:
        move.l #5,session_phase
        bra .draw
.options:
        bsr session_options_input
        ifd NATIVE_PRESENTATION
        cmp.l #6,session_phase
        bge presentation_update
        endif
        bra .draw
.selection:
        lea session_class,a2
        moveq #1,d2
        cmp.l #1,session_phase
        beq .arrows
        lea session_track,a2
        moveq #2,d2
.arrows:
        bsr session_menu_arrows
.enter:
        cmp.b #$44,d6
        bne .draw
        clr.l session_phase
        clr.l driving_keys
.draw:
        move.l session_phase,d0
        cmp.l #5,d0
        bne .palette
        moveq #3,d0
.palette:
        bsr session_choose_palette
        move.l session_phase,d0
        lsl.l #4,d0
        add.l session_track,d0
        move.l session_class,d1
        lsl.l #2,d1
        add.l d1,d0
        move.l session_main_choice,d1
        lsl.l #8,d1
        add.l d1,d0
        move.l session_option,d1
        lsl.l #8,d1
        lsl.l #4,d1
        add.l d1,d0
        move.l session_view,d1
        swap d1
        add.l d1,d0
        move.l session_manual,d1
        swap d1
        lsl.l #4,d1
        add.l d1,d0
        cmp.l session_menu_drawn,d0
        beq .draw_done
        move.l d0,session_menu_drawn
        move.l session_palette_id,d0
        lea session_menu_table,a0
        move.l (a0,d0.l*4),a0
        lea chunky,a1
        move.w #15999,d0
.copy_menu:
        move.l (a0)+,(a1)+
        dbra d0,.copy_menu
        tst.l session_phase
        bne .not_main
        bsr session_main_mark
        bra .draw_done
.not_main:
        cmp.l #5,session_phase
        bne .not_options
        bsr session_options_draw
        bra .draw_done
.not_options:
        ; Original menu artwork, with a small white selection underline.
        cmp.l #1,session_phase
        bne .track_mark
        moveq #14,d0
        tst.l session_class
        beq .kart_mark
        move.l #224,d0
.kart_mark:
        add.l #190*320,d0
        moveq #80,d1
        bra .mark
.track_mark:
        cmp.l #2,session_phase
        bne .draw_done
        move.l session_track,d0
        mulu.l #100,d0
        add.l #159*320+25,d0
        moveq #66,d1
.mark:
        lea chunky,a0
        adda.l d0,a0
        ; Index is selected from the artwork's exact palette by the generator.
        move.l session_phase,d0
        lea session_white,a1
        move.b (a1,d0.l),d0
        subq.w #1,d1
.line:
        move.b d0,(a0)+
        dbra d1,.line
.draw_done:
        moveq #1,d0
        rts
session_choose_palette:
        cmp.l session_palette_id,d0
        beq .done
        move.l d0,session_palette_id
        lea session_palette_table,a0
        move.l (a0,d0.l*4),session_palette_ptr
        st session_palette_dirty
.done:
        rts
session_load_track:
        movem.l d2-d7/a2-a6,-(sp)
        move.l session_track,d0
        move.l d0,snapshot_main+$7618
        lea session_track_table,a0
        move.l (a0,d0.l*4),a0
        lea snapshot_h7,a1
        move.l #$95180,d0
        bsr session_copy_bytes
        move.l session_track,d0
        add.l d0,d0
        addq.l #1,d0
        sub.l session_class,d0
        lsl.l #4,d0
        lea session_resource_table,a2
        adda.l d0,a2
        move.l (a2),a0
        move.l 4(a2),d0
        lea snapshot_h8,a1
        bsr session_copy_bytes
        lea snapshot_h8,a0
        move.l #snapshot_h8+40,d0
        moveq #4,d1
.relocate_ai:
        add.l d0,(a0)+
        dbra d1,.relocate_ai
        move.l 8(a2),a0
        move.l 12(a2),d0
        lea snapshot_h18+16,a1
        bsr session_copy_bytes
        tst.l session_class
        sne snapshot_main+$762a
        move.l session_track,d0
        lea mip_tracks,a0
        move.l (a0,d0.l*4),mip_texture
        clr.l low_texture_source
        move.l snapshot_main+$c83e,a0
        bsr low_texture_prepare
        clr.b snapshot_main+$2c19
        clr.b snapshot_main+$74d
        movem.l (sp)+,d2-d7/a2-a6
        rts
session_copy_bytes:
        move.l d0,d1
        lsr.l #2,d1
        beq .tail
.long:
        move.l (a0)+,(a1)+
        subq.l #1,d1
        bne .long
.tail:
        and.l #3,d0
        beq .done
.byte:
        move.b (a0)+,(a1)+
        subq.l #1,d0
        bne .byte
.done:
        rts
session_after_frame:
        tst.b flyover_active
        bne .done
        tst.b snapshot_main+$7622
        beq .done
        ifd AGA_DIRECT_LOW
        tst.b resolution_active
        beq .materialized
        bsr materialize_low_frame
.materialized:
        endif
        ifd RTG_VARIABLE
        ; Results are original 4:3 bitmap artwork. Materialise the legacy
        ; scene once for its frozen background, never on ordinary race frames.
        tst.b rtgd_rendered
        bne .rtgd_materialize
        tst.b rtgv_legacy_fast
        bne .rtgv_results_ready
.rtgd_materialize:
        lea live_frame_config,a0
        bsr race_frame1x1
.rtgv_results_ready:
        clr.b rtgv_scene_ready
        endif
        move.l #4,session_phase
        bsr session_records_collect
        bsr session_results
.done:
        rts
        dc.b 'VKSE'
        dc.l session_phase,session_track,session_class,session_event
        dc.l session_load_track,session_prepare,session_palette_id
session_menu_table: dc.l session_menu_0,session_menu_1,session_menu_2,session_menu_3
session_palette_table:
        dc.l session_palette_0,session_palette_1,session_palette_2,session_palette_3
        ifd LIVE_RACE
        dc.l session_race_palette
        else
        dc.l rtg_palette32
        endif
        ifd NATIVE_PRESENTATION
        dc.l presentation_title_palette,presentation_credits_palette,presentation_publisher_palette
        endif
        ifd LIVE_RACE
session_race_palette: incbin 'build/integration-palette.copper'
        endif
        ifd NATIVE_PRESENTATION
        include 'session_presentation.s'
        endif
        include 'session_results.s'
        include 'session_records.s'
        ifd PERSIST_SETTINGS
        include 'session_settings.s'
        endif
        include 'session_menus.s'
        include 'native_audio.s'
        include 'native_music.s'
        include 'build/session_assets.i'
        section session_workspace,bss
session_phase: ds.l 1
session_track: ds.l 1
session_class: ds.l 1
session_main_choice: ds.l 1
session_mode: ds.l 1
session_view: ds.l 1
session_manual: ds.l 1
session_option: ds.l 1
session_event: ds.b 1
session_key_held: ds.b 128
session_palette_dirty: ds.b 1
        even
session_menu_drawn: ds.l 1
session_palette_id: ds.l 1
session_palette_ptr: ds.l 1
        section code,code

session_write_status:
        lea session_report,a0
        move.l session_phase,(a0)+
        move.l session_track,(a0)+
        move.l session_class,(a0)+
        move.l snapshot_main+$75f0,(a0)+
        move.l snapshot_main+$7608,(a0)+
        move.l audio_status,(a0)+
        move.l audio_updates,(a0)+
        move.l audio_effects,(a0)+
        move.l #session_report_name,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .done
        move.l d0,d7
        move.l d0,d1
        move.l #session_report,d2
        moveq #32,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.done:
        rts
session_report: dcb.l 8,0
session_report_name: dc.b 'PROGDIR:session-status.bin',0
        even
