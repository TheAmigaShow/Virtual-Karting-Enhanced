; OS timer.device clock: 50 simulation ticks/s, independent of presentation.
; Catch-up is capped at eight ticks after a long stall. No chipset timing reads.
        section code,code
live_clock_open:
        movem.l d2-d7/a2-a6,-(sp)
        move.l $4.w,a6
        jsr -666(a6)
        move.l d0,clock_port
        beq .done
        move.l d0,a0
        moveq #64,d0
        jsr -654(a6)
        move.l d0,clock_io
        beq .done
        move.l d0,a1
        lea clock_device(pc),a0
        moveq #0,d0
        moveq #0,d1
        jsr -444(a6)
        tst.l d0
        bne .done
        move.l clock_io(pc),a0
        move.l 20(a0),clock_base
        move.l clock_base(pc),a6
        lea clock_last(pc),a0
        jsr -66(a6)
        move.l #20000,clock_accum
        st clock_enabled
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
live_clock_close:
        movem.l d2-d7/a2-a6,-(sp)
        move.l $4.w,a6
        tst.b clock_enabled
        beq .request
        move.l clock_io(pc),a1
        jsr -450(a6)
        clr.b clock_enabled
.request:
        move.l clock_io(pc),d0
        beq .port
        move.l d0,a0
        jsr -660(a6)
.port:
        move.l clock_port(pc),d0
        beq .done
        move.l d0,a0
        jsr -672(a6)
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
live_clock_update:
        tst.b clock_enabled
        beq .return
        movem.l d2-d7/a2-a6,-(sp)
        move.l clock_base(pc),a6
        lea clock_now(pc),a0
        jsr -66(a6)
        move.l clock_now(pc),d0
        sub.l clock_last(pc),d0
        bmi .reset
        cmp.l #1,d0
        bgt .stall
        mulu.l #1000000,d0
        add.l clock_now+4(pc),d0
        sub.l clock_last+4(pc),d0
        bmi .reset
        cmp.l #160000,d0
        bls .elapsed
.stall:
        move.l #160000,d0
        bra .elapsed
.reset:
        moveq #0,d0
.elapsed:
        move.l clock_now(pc),clock_last
        move.l clock_now+4(pc),clock_last+4
        add.l clock_accum(pc),d0
        moveq #0,d1
.tick:
        cmp.l #20000,d0
        blo .done
        sub.l #20000,d0
        addq.l #1,d1
        bra .tick
.done:
        move.l d0,clock_accum
        move.l d1,live_due_ticks
        movem.l (sp)+,d2-d7/a2-a6
.return:
        rts
clock_port: dc.l 0
clock_io: dc.l 0
clock_base: dc.l 0
clock_last: dc.l 0,0
clock_now: dc.l 0,0
clock_accum: dc.l 0
clock_enabled: dc.b 0
clock_device: dc.b 'timer.device',0
        even
live_due_ticks: dc.l 1
clock_api:
        dc.b 'VKCK'
        dc.l live_clock_update,clock_base,clock_last,clock_now,clock_accum,clock_enabled,live_due_ticks
