        section code,code
measure_suite:
        bsr live_setup
        bsr live_clock_open
        lea bench_result+4,a0
        move.l a0,bench_ptr
        lea sizes,a0
        move.l a0,next_size
.size:
        move.l next_size,a0
        move.l (a0)+,rtgv_width
        beq .finished
        move.l (a0)+,rtgv_height
        move.l (a0)+,repeats
        move.l a0,next_size
        bsr rtgv_surface_open
        tst.l d0
        beq .failed
        cmp.l #200,rtgv_height
        seq rtgv_legacy_fast
        bne .prepare
        bra .ready
.prepare:
        bsr rtgv_player_open
        tst.l d0
        beq .failed
        bsr rtgv_hud_open
        tst.l d0
        beq .failed
        pea rtgv_skymap
        pea rtgv_layout
        jsr rtg_sky_map
        addq.l #8,sp
.ready:
        clr.l pose
.pose:
        move.b #1,requested_track
        bsr reset_engine
        clr.b flyover_active
        move.l #36,remaining
        tst.l pose
        beq .race
        bsr fly_begin
        move.l #200,remaining
.fly:
        bsr fly_step
        subq.l #1,remaining
        bne .fly
        bra .sample
.race:
        bsr step
        subq.l #1,remaining
        bne .race
.sample:
        clr.b resolution_requested
.mode:
        bsr paint
        bsr paint
        move.l bench_ptr,a0
        move.l rtgv_width,(a0)+
        move.l rtgv_height,(a0)+
        move.l pose,(a0)+
        moveq #0,d0
        move.b resolution_requested,d0
        move.l d0,(a0)+
        move.l repeats,(a0)+
        move.l a0,bench_ptr
        move.l repeats,remaining
.frame:
        bsr stamp
        move.l d0,start_time
        bsr paint
        bsr stamp
        move.l bench_ptr,a0
        move.l bg_start,d1
        sub.l start_time,d1
        move.l d1,(a0)+
        move.l bg_end,d1
        sub.l bg_start,d1
        move.l d1,(a0)+
        move.l obj_end,d1
        sub.l bg_end,d1
        move.l d1,(a0)+
        sub.l start_time,d0
        move.l d0,(a0)+
        move.l a0,bench_ptr
        subq.l #1,remaining
        bne .frame
        eor.b #1,resolution_requested
        bne .mode
        addq.l #1,pose
        cmp.l #2,pose
        blo .pose
        bsr rtgv_player_close
        bsr rtgv_hud_close
        bsr rtgv_surface_close
        bra .size
.finished:
        move.l dosbase,a6
        move.l #benchfile,d1
        move.l #1006,d2
        jsr -30(a6)
        move.l d0,d7
        beq .failed
        move.l d0,d1
        move.l #bench_result,d2
        move.l bench_ptr,d3
        sub.l d2,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.failed:
        bsr live_clock_close
        rts
stamp:
        move.l clock_base,a6
        lea timer_read,a0
        jsr -60(a6)
        move.l d0,bench_result
        move.l timer_read+4,d0
        rts
        section timing_data,data
sizes: dc.l 320,200,14,320,240,14,320,256,14,640,480,12,1280,720,9,1920,1080,7,0
benchfile: dc.b 'PROGDIR:render07.bin',0
        even
bench_ptr: dc.l 0
start_time: dc.l 0
bg_start: dc.l 0
bg_end: dc.l 0
obj_end: dc.l 0
pose: dc.l 0
repeats: dc.l 0
next_size: dc.l 0
remaining: dc.l 0
timer_read: dc.l 0,0
bench_result: dcb.l 1800,0
        section code,code
