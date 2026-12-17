; Paired benchmark. Rotate A/B order on every pass through six variants.
        section code,code
measure08:
        move.l a6,bench_dos
        bsr live_setup
        bsr live_clock_open
        move.l #320,d0
        move.l #200,d1
        moveq #0,d3
        jsr c2p1x1_8_c5_030_init
        move.l #samples+4,out_ptr
        move.b #1,requested_track
        clr.l pose
.pose:
        bsr reset_engine
        clr.b flyover_active
        btst #0,pose+3
        beq .race
        bsr fly_begin
        move.l #200,counter
.fly:
        bsr fly_step
        subq.l #1,counter
        bne .fly
        bra .ready
.race:
        move.l #36,counter
.drive:
        bsr step
        subq.l #1,counter
        bne .drive
.ready:
        clr.l pass
.pass:
        move.l #6,counter
        move.l pass,d0
        divu.w #6,d0
        swap d0
        and.l #65535,d0
        move.l d0,variant
.each:
        move.l variant,d0
        lea options,a0
        move.b (a0,d0.l*4),resolution_requested
        move.b 1(a0,d0.l*4),bench_sky
        move.b 2(a0,d0.l*4),bench_direct
        move.b 3(a0,d0.l*4),bench_ground
        bsr stamp08
        move.l d0,first
        bsr paint
        bsr stamp08
        move.l d0,middle
        lea chunky,a0
        lea planar1,a1
        bsr resolution_c2p
        bsr stamp08
        move.l out_ptr,a0
        move.l pose,(a0)+
        move.l pass,(a0)+
        move.l variant,(a0)+
        move.l middle,d1
        sub.l first,d1
        move.l d1,(a0)+
        sub.l middle,d0
        move.l d0,(a0)+
        move.l a0,out_ptr
        addq.l #1,variant
        cmp.l #6,variant
        blo .more
        clr.l variant
.more:
        subq.l #1,counter
        bne .each
        addq.l #1,pass
        cmp.l #32,pass
        blo .pass
        addq.l #1,pose
        cmp.l #2,pose
        bne .keep
        move.b #3,requested_track
.keep:
        cmp.l #4,pose
        blo .pose
        move.l bench_dos,a6
        move.l #filename08,d1
        move.l #1006,d2
        jsr -30(a6)
        move.l d0,d7
        beq .failed
        move.l d0,d1
        move.l #samples,d2
        move.l out_ptr,d3
        sub.l d2,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.failed:
        bsr live_clock_close
        move.l bench_dos,a6
        rts
stamp08:
        move.l clock_base,a6
        lea timer08,a0
        jsr -60(a6)
        move.l d0,samples
        move.l timer08+4,d0
        rts
        section time08,data
filename08: dc.b 'PROGDIR:timing.bin',0
        even
options: dc.b 0,0,0,0, 0,1,0,0, 1,0,0,0, 1,0,1,0, 1,0,1,1, 1,0,0,1
bench_dos: dc.l 0
bench_sky: dc.b 0
bench_direct: dc.b 0
bench_ground: dc.b 0,0
out_ptr: dc.l 0
counter: dc.l 0
pose: dc.l 0
variant: dc.l 0
pass: dc.l 0
first: dc.l 0
middle: dc.l 0
timer08: dc.l 0,0
samples: dcb.l 3841,0
        section code,code
