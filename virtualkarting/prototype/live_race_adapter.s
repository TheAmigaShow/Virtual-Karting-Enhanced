        ifd STARTUP_FLYOVER
LIVE_TRACE_MAX equ 4000
        else
LIVE_TRACE_MAX equ 1000
        endif
; OS caller -> original tick/camera -> original background/object submission ->
; 1x1 scene/HUD/cockpit compositor. Single-threaded experimental race-state loop.
        section code,code
live_setup:
        lea live_context,a0
        move.l #snapshot_main,(a0)+
        move.l #snapshot_h20+8,(a0)+
        move.l #snapshot_h25,(a0)+
        move.l #live_frame_keys,(a0)+
        move.l #live_hardware+$1c9,(a0)+
        ; Fix split Copper HUD pointers captured before native relocation.
        lea snapshot_h24+$44,a3
        lea live_heads,a4
        moveq #7,d7
.head:
        moveq #0,d0
        move.w 2(a3),d0
        swap d0
        move.w 6(a3),d0
        sub.l #$2008,d0
        add.l #snapshot_chip,d0
        move.l d0,(a4)+
        lea 8(a3),a3
        dbra d7,.head
        ifd NATIVE_SESSION
        bsr session_init
        else
        ifd STARTUP_FLYOVER
        bsr flyover_begin
        else
        ifd FRESH_RACE
        bsr fresh_race_begin
        endif
        endif
        endif
        rts
live_render:
        move.b resolution_requested,resolution_active
        movem.l d2-d7/a2-a6,-(sp)
        ifd NATIVE_SESSION
        bsr joystick_update
        endif
        bsr live_clock_update
        ifd NATIVE_SESSION
        bsr session_prepare
        tst.l d0
        beq .race
        movem.l (sp)+,d2-d7/a2-a6
        rts
.race:
        endif
        move.l driving_keys,live_frame_keys
        ifd NATIVE_SESSION
        move.l joystick_keys,d0
        or.l d0,live_frame_keys
        endif
        move.l live_due_ticks,d7
        beq .no_ticks
        subq.l #1,d7
.tick:
        ifd STARTUP_FLYOVER
        tst.b flyover_active
        beq .race_tick
        bsr flyover_tick
        bra .tick_done
.race_tick:
        endif
        lea live_context,a0
        bsr live_tick_step
.tick_done:
        dbra d7,.tick
.no_ticks:
        move.l sp,live_saved_sp
        move.l snapshot_h20+8,live_old_soft
        lea live_soft_end-4,a0
        move.l #live_after_frame,(a0)
        move.l a0,snapshot_h20+8
        clr.b live_affine_mode
        clr.b live_sky_mode
        clr.l live_object_count
        lea live_hardware+$1c9,sp
        jmp snapshot_main+$c410
live_after_frame:
        move.l live_saved_sp,sp
        move.l live_old_soft,snapshot_h20+8
        ifd FRESH_RACE
        bsr fresh_hud_heads
        endif
        ; Read fresh cockpit position/control and payload pointers.
        lea snapshot_h24,a3
        lea live_pairs,a4
        moveq #0,d7
.pair:
        move.l d7,d0
        lsl.l #3,d0
        lea $616(a3,d0.l),a0
        moveq #0,d1
        moveq #0,d2
        move.w (a0),d1
        move.w $18(a0),d2
        move.l d1,d3
        lsr.l #8,d3
        btst #2,d2
        beq .y
        add.l #256,d3
.y:
        move.l d2,d4
        lsr.l #8,d4
        btst #1,d2
        beq .end
        add.l #256,d4
.end:
        sub.l d3,d4
        tst.l d3
        bne .visible
        moveq #0,d4
.visible:
        and.l #255,d1
        add.l d1,d1
        and.l #1,d2
        add.l d2,d1
        sub.l #128,d1
        sub.l #65,d3
        add.l d0,d0
        lea $67c(a3,d0.l),a0
        moveq #0,d0
        move.w 2(a0),d0
        swap d0
        move.w 6(a0),d0
        move.l d0,(a4)+
        moveq #0,d0
        move.w 10(a0),d0
        swap d0
        move.w 14(a0),d0
        move.l d0,(a4)+
        move.l d1,(a4)+
        move.l d3,(a4)+
        move.l d4,(a4)+
        addq.l #1,d7
        cmp.l #3,d7
        blt .pair
        lea live_frame_config,a0
        move.l #snapshot_main+$8494,(a0)+
        move.l snapshot_main+$c864,(a0)+
        move.l snapshot_main+$c83e,(a0)+
        move.l snapshot_main+$7146,(a0)+
        move.l #chunky,(a0)+
        move.l #race_track_lut,(a0)+
        move.l #live_heads,(a0)+
        move.l #hud_lut,(a0)+
        move.l #live_pairs,(a0)+
        move.l #cockpit_lut,(a0)+
        move.l live_object_count,(a0)+
        move.l #live_objects,(a0)+
        ifd PERF_PROFILE
        move.l d0,-(sp)
        moveq #0,d0
        bsr profile_render_mark
        move.l (sp)+,d0
        endif
        lea live_frame_config,a0
        ifd RTG_VARIABLE
        bsr rtgv_render_scene
        else
        bsr race_frame1x1
        endif
        ifd NATIVE_SESSION
        bsr session_after_frame
        endif
        bsr live_record_trace
        ifd PERF_PROFILE
        move.l d0,-(sp)
        moveq #4,d0
        bsr profile_render_mark
        move.l (sp)+,d0
        endif
        movem.l (sp)+,d2-d7/a2-a6
        rts
live_record_trace:
        move.l live_trace_count,d0
        cmp.l #LIVE_TRACE_MAX,d0
        bge .done
        mulu.l #44,d0
        lea live_trace_records,a1
        adda.l d0,a1
        lea snapshot_main+$8494,a0
        moveq #4,d1
.camera:
        move.l (a0)+,(a1)+
        dbra d1,.camera
        move.l live_frame_keys,(a1)+
        move.l snapshot_main+$941c,(a1)+
        move.l snapshot_main+$93e4,(a1)+
        move.l snapshot_main+$93ec,(a1)+
        move.l frame_number,(a1)+
        move.l live_due_ticks,(a1)+
        addq.l #1,live_trace_count
.done:
        rts
live_write_trace:
        ifd MEMORY_PROFILE
        bsr memory_profile_write
        endif
        ifd PERF_PROFILE
        bsr profile_write
        endif
        movem.l d2-d7/a2-a6,-(sp)
        ifd NATIVE_SESSION
        bsr session_records_collect
        bsr session_records_save
        ifd PERSIST_SETTINGS
        bsr settings_save
        endif
        bsr session_write_status
        bsr session_write_menu_status
        bsr session_write_music_status
        bsr joystick_write_status
        endif
        move.l #live_trace_name,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .done
        move.l d0,d7
        move.l d0,d1
        move.l #live_trace_count,d2
        move.l live_trace_count,d3
        mulu.l #44,d3
        addq.l #4,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
live_trace_name: dc.b 'PROGDIR:live-trace.bin',0
        even
live_collect_object:
        move.l sp,live_collect_sp
        lea live_collect_end,sp
        movem.l d0-d7/a0-a6,-(sp)
        move.l live_object_count,d0
        cmp.l #32,d0
        bge .full
        mulu.l #84,d0
        lea live_objects,a1
        adda.l d0,a1
        lea snapshot_main+$12664,a0
        moveq #20,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        addq.l #1,live_object_count
.full:
        movem.l (sp)+,d0-d7/a0-a6
        move.l live_collect_sp,sp
        jmp snapshot_main+$12650
        even
live_api:
        dc.b 'VKAP'
        dc.l live_setup,live_render,driving_keys,chunky,frame_number,live_trace_count,live_due_ticks
        include 'live_tick_bridge.s'
        include 'live_clock.s'
        include 'live_sky.s'
        include 'live_affine.s'
        ifd FRESH_RACE
        include 'fresh_race.s'
        endif
        ifd STARTUP_FLYOVER
        include 'live_flyover.s'
        endif
        ifd NATIVE_SESSION
        include 'native_session.s'
        endif
        section live_workspace,bss
live_context: ds.l 5
live_frame_config: ds.l 12
live_heads: ds.l 8
live_pairs: ds.b 60
live_objects: ds.b 2688
live_object_count: ds.l 1
live_saved_sp: ds.l 1
live_old_soft: ds.l 1
live_collect_sp: ds.l 1
live_soft: ds.b 4096
live_soft_end:
live_collect_stack: ds.b 2048
live_collect_end:
live_hardware: ds.b 4096

live_trace_count: ds.l 1
live_trace_records: ds.b LIVE_TRACE_MAX*44
live_frame_keys: ds.l 1

        ifd PERF_PROFILE
        include 'frame_profile.s'
        endif

        ifd MEMORY_PROFILE
        include 'memory_profile.s'
        endif
