        section code,code
bench_run:
        movem.l d2-d7/a2-a6,-(sp)
        ifd MIP_TEST
        move.b #MIP_TEST,mip_enabled
        endif
        move.l #bench_pixels,bench_pixel_pointer
        move.l #camera_data,camera_pointer
        clr.w mip_notice_frames
        clr.b clock_enabled
        clr.l live_due_ticks
        lea bench_data+8,a5
        clr.l bench_class
.class:
        moveq #0,d7
.track:
        moveq #0,d6
.view:
        tst.b flyover_active
        beq .no_restore
        bsr flyover_finish
.no_restore:
        move.l d7,session_track
        move.l bench_class,session_class
        bsr session_load_track
        bsr fresh_race_begin
        move.l #3,session_phase
        clr.b flyover_active
        clr.l live_due_ticks
        st snapshot_main+$c7dc
        tst.l d6
        beq .view_ready
        cmp.l #1,d6
        bne .flyover
        clr.b snapshot_main+$c7dc
        bra .view_ready
.flyover:
        bsr flyover_begin
        move.l #50-1,d4
        cmp.l #2,d6
        beq .fly_tick
        move.l #500-1,d4
        cmp.l #3,d6
        beq .fly_tick
        move.l #1000-1,d4
.fly_tick:
        bsr flyover_tick
        dbra d4,.fly_tick
.view_ready:
        moveq #0,d5
.mode:
        move.b d5,resolution_requested
        bsr live_render
        bsr bench_present
        bsr bench_pace
        bsr live_render
        bsr bench_present
        bsr bench_pace
        move.l d7,(a5)+
        move.l d6,(a5)+
        move.l d5,(a5)+
        move.l #16,(a5)+
        clr.l (a5)
        clr.l 4(a5)
        clr.l 8(a5)
        clr.l 12(a5)
        move.l #16,bench_left
.frame:
        bsr bench_now
        move.l d0,bench_start
        move.l d0,bench_stamp
        bsr live_render
        bsr bench_now
        move.l d0,d1
        sub.l bench_stamp,d0
        add.l d0,(a5)
        move.l d1,bench_stamp
        bsr bench_present
        bsr bench_now
        move.l d0,d1
        sub.l bench_stamp,d0
        add.l d0,4(a5)
        move.l d1,bench_stamp
        bsr bench_pace
        bsr bench_now
        move.l d0,d1
        sub.l bench_stamp,d0
        add.l d0,8(a5)
        sub.l bench_start,d1
        add.l d1,12(a5)
        subq.l #1,bench_left
        bne .frame
        bsr capture_camera
        bsr bench_capture
        lea 16(a5),a5
        addq.l #1,d5
        cmp.l #2,d5
        blt .mode
        addq.l #1,d6
        cmp.l #5,d6
        blt .view
        addq.l #1,d7
        cmp.l #3,d7
        blt .track
        addq.l #1,bench_class
        cmp.l #2,bench_class
        blt .class
        lea bench_name,a0
        lea bench_data,a1
        move.l #1928,d3
        bsr bench_write
        lea bench_pixels_name,a0
        lea bench_pixels,a1
        move.l #320*BENCH_HEIGHT*60,d3
        bsr bench_write
        lea camera_name,a0
        lea camera_data,a1
        move.l #60*28,d3
        bsr bench_write
        st clock_enabled
        movem.l (sp)+,d2-d7/a2-a6
        rts
bench_present:
        ifd BENCH_AGA
        movem.l d2-d7/a2-a6,-(sp)
        lea chunky,a0
        move.l back_buffer,a1
        bsr resolution_c2p
        movem.l (sp)+,d2-d7/a2-a6
        rts
        else
        movem.l d2-d7/a2-a6,-(sp)
        bsr rtgv_present_frame
        bsr rtgv_transition_begin
        ifd BENCH_DIRECT
        bsr rtgd_present
        tst.l d0
        bne .finish
        endif
        move.l gfxbase,a6
        move.l rtg_screen,a0
        lea 84(a0),a0
        move.l rtgv_framebuffer,a2
        moveq #0,d0
        moveq #0,d1
        move.l rtgv_width,d2
        subq.l #1,d2
        move.l rtgv_height,d3
        subq.l #1,d3
        move.l rtgv_layout+8,d4
        jsr -1056(a6)
.finish:
        bsr rtgv_transition_finish
        movem.l (sp)+,d2-d7/a2-a6
        rts
        endif
bench_pace:
        ifd BENCH_AGA
        rts
        endif
        ifd BENCH_DIRECT
        tst.b rtgd_flipped
        bne .done
        endif
        move.l a6,-(sp)
        ifnd BENCH_AGA
        move.l gfxbase,a6
        jsr -270(a6)
        endif
        move.l (sp)+,a6
.done:
        rts
bench_now:
        move.l clock_base,a6
        lea bench_eclock,a0
        jsr -60(a6)
        move.l d0,bench_data+4
        move.l bench_eclock+4,d0
        rts
        section bench_data,data
bench_name: dc.b 'PROGDIR:mipmap-benchmark.bin',0
        even
bench_data: dc.b 'VKD1'
        dc.l 0
        dcb.l 480,0
        section bench_state,bss
bench_start: ds.l 1
bench_stamp: ds.l 1
bench_left: ds.l 1
bench_eclock: ds.l 2

        section code,code
bench_capture:
        movem.l d0-d7/a0-a6,-(sp)
        ifd BENCH_AGA
        tst.b resolution_active
        beq .source
        bsr materialize_low_frame
.source:
        lea chunky,a0
        else
        bsr rtgd_snapshot
        move.l rtgv_surface,a0
        endif
        move.l bench_pixel_pointer,a1
        move.l #320*BENCH_HEIGHT/4-1,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        move.l a1,bench_pixel_pointer
        movem.l (sp)+,d0-d7/a0-a6
        rts
bench_write:
        movem.l d0-d7/a0-a6,-(sp)
        move.l a0,d6
        move.l a1,a5
        move.l d3,d5
        move.l $4.w,a6
        lea dosname,a1
        moveq #0,d0
        jsr -552(a6)
        move.l d0,a6
        move.l d6,d1
        move.l #1006,d2
        jsr -30(a6)
        move.l d0,d7
        move.l d0,d1
        move.l a5,d2
        move.l d5,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
        movem.l (sp)+,d0-d7/a0-a6
        rts
        section bench_extra,data
bench_pixels_name: dc.b 'PROGDIR:mipmap-frames.bin',0
        even
        section bench_pixels,bss
bench_pixel_pointer: ds.l 1
bench_pixels: ds.b 320*BENCH_HEIGHT*60

        section code,code
capture_camera:
        movem.l d0-d1/a0-a1,-(sp)
        lea snapshot_main+$8494,a0
        move.l camera_pointer,a1
        rept 5
        move.l (a0)+,(a1)+
        endr
        moveq #0,d0
        move.b live_affine_mode,d0
        move.l d0,(a1)+
        move.l snapshot_main+$c83e,d0
        sub.l #snapshot_h7,d0
        move.l d0,(a1)+
        move.l a1,camera_pointer
        movem.l (sp)+,d0-d1/a0-a1
        rts
        section camera_meta,data
camera_name: dc.b 'PROGDIR:filter-cameras.bin',0
        even
        section camera_state,bss
camera_pointer: ds.l 1
camera_data: ds.l 60*7

        section bench_class_state,bss
bench_class: ds.l 1
