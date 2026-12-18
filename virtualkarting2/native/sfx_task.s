; VK2 race sound. Only the owner of the audio port may wait on its IO.
; The game writes one immutable 16-byte snapshot per simulated tick.
; On single-CPU Exec, Forbid protects just the queue, never a device call.
        section code,code
sfx_begin:
        movem.l d2-d7/a2-a6,-(sp)
        clr.b audio_effect_pending
        clr.l sfx_flags
        clr.w sfx_read
        move.l 4.w,a6
        moveq #-1,d0
        jsr -330(a6)                 ; AllocSignal
        tst.l d0
        bmi .fallback
        move.l d0,sfx_bit
        moveq #1,d1
        lsl.l d0,d1
        move.l d1,sfx_mask
        suba.l a1,a1
        jsr -294(a6)                 ; FindTask
        move.l d0,sfx_parent
        lea sfx_task,a1
        moveq #22,d0
.clear:
        clr.l (a1)+
        dbra d0,.clear
        lea sfx_task,a1
        move.b #1,8(a1)              ; NT_TASK
        move.b #5,9(a1)
        move.l #sfx_name,10(a1)
        move.l #sfx_stack,58(a1)
        move.l #sfx_top,62(a1)
        move.l #sfx_top,54(a1)
        lea 74(a1),a0                ; tc_MemEntry (static task and stack)
        lea 4(a0),a2
        move.l a2,(a0)
        move.l a0,8(a0)
        lea sfx_main,a2
        suba.l a3,a3
        jsr -282(a6)                 ; AddTask (Exec V37+)
        tst.l d0
        beq .failed
        move.l sfx_mask,d0
        jsr -318(a6)                 ; wait until devices are ready
        tst.b sfx_active
        bne .done
.failed:
        move.l sfx_bit,d0
        jsr -336(a6)
.fallback:
        addq.l #1,sfx_fallbacks
        bsr native_audio_open
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts

sfx_end:
        tst.b sfx_active
        beq native_audio_close
        movem.l d2-d7/a2-a6,-(sp)
        move.l 4.w,a6
        st sfx_stop
        move.l sfx_mask,d0
        jsr -318(a6)
        clr.b sfx_active
        move.l sfx_bit,d0
        jsr -336(a6)
        movem.l (sp)+,d2-d7/a2-a6
        rts

sfx_main:
        move.l 4.w,a6
        jsr -666(a6)
        move.l d0,sfx_port
        beq .exit
        move.l d0,a0
        moveq #40,d0
        jsr -654(a6)
        move.l d0,sfx_timer
        beq .port
        move.l d0,a1
        lea clock_device,a0
        moveq #0,d0                  ; UNIT_MICROHZ, independent of PAL/NTSC
        moveq #0,d1
        jsr -444(a6)
        tst.l d0
        bne .request
        bsr native_audio_open
        tst.b audio_enabled
        beq .close
        st sfx_active
        move.l sfx_parent,a1
        move.l sfx_mask,d0
        jsr -324(a6)
        bsr .now
        move.l sfx_now,sfx_deadline
        move.l sfx_now+4,sfx_deadline+4
.loop:
        tst.b sfx_stop
        bne .close
        ; Subtract processing time from the next relative timer request.
        add.l #20000,sfx_deadline+4
        cmp.l #1000000,sfx_deadline+4
        blo .time
        sub.l #1000000,sfx_deadline+4
        addq.l #1,sfx_deadline
.time:
        bsr .now
        move.l sfx_deadline,d0
        sub.l sfx_now,d0
        cmp.l #1,d0
        bhi .resync
        mulu.l #1000000,d0
        add.l sfx_deadline+4,d0
        sub.l sfx_now+4,d0
        beq .resync
        cmp.l #20000,d0
        bls .sleep
.resync:
        move.l sfx_now,sfx_deadline
        move.l sfx_now+4,sfx_deadline+4
        bra .loop
.sleep:
        move.l sfx_timer,a1
        move.w #9,28(a1)             ; TR_ADDREQUEST
        clr.l 32(a1)
        move.l d0,36(a1)
        jsr -456(a6)
        tst.b d0
        bne .error
        tst.b sfx_stop
        bne .close
        addq.l #1,sfx_wakes
        bsr sfx_consume
        bra .loop
.now:
        move.l sfx_timer,a0
        move.l 20(a0),a6
        lea sfx_now,a0
        jsr -66(a6)
        move.l 4.w,a6
        rts
.error:
        st sfx_error
.close:
        bsr native_audio_close
        move.l sfx_timer,a1
        jsr -450(a6)
.request:
        move.l sfx_timer,a0
        jsr -660(a6)
.port:
        move.l sfx_port,a0
        jsr -672(a6)
.exit:
        ; Do not let the parent reuse the stack or unload this segment
        ; between the acknowledgement and self-removal.
        jsr -132(a6)
        move.l sfx_parent,a1
        move.l sfx_mask,d0
        jsr -324(a6)
        suba.l a1,a1
        jmp -288(a6)

sfx_publish:
        tst.b sfx_active
        beq .return
        movem.l d0-d2/a0-a1/a6,-(sp)
        move.l 4.w,a6
        jsr -132(a6)
        moveq #0,d0
        move.b sfx_write,d0
        move.b d0,d1
        sub.b sfx_read,d1
        cmp.b #8,d1
        blo .room
        addq.b #1,sfx_read           ; bound latency to one catch-up batch
        addq.l #1,sfx_drops
.room:
        and.w #7,d0
        lsl.w #4,d0
        lea sfx_ring,a0
        lea (a0,d0.w),a0
        bsr sfx_snapshot
        addq.b #1,sfx_write
        addq.l #1,sfx_posts
        jsr -138(a6)
        movem.l (sp)+,d0-d2/a0-a1/a6
.return:
        rts

sfx_snapshot:
        move.l custom_shadow+$a6,(a0)
        tst.w pitch_out
        beq .raw
        move.w pitch_out,(a0)
.raw:
        move.l custom_shadow+$b6,4(a0)
        move.l custom_shadow+$d6,8(a0)
        clr.l 12(a0)
        tst.b audio_effect_pending
        beq .done
        move.l audio_effect_table,12(a0)
        clr.b audio_effect_pending
.done:
        rts

sfx_consume:
        jsr -132(a6)
        moveq #0,d0
        move.b sfx_read,d0
        cmp.b sfx_write,d0
        beq .empty                   ; DMA loops hold the last valid state
        and.w #7,d0
        lsl.w #4,d0
        lea sfx_ring,a0
        lea (a0,d0.w),a0
        lea sfx_current,a1
        move.l (a0)+,(a1)+
        move.l (a0)+,(a1)+
        move.l (a0)+,(a1)+
        move.l (a0)+,(a1)+
        addq.b #1,sfx_read
        addq.l #1,sfx_played
        jsr -138(a6)
        bra sfx_apply
.empty:
        jmp -138(a6)

; Called by the main loop only when independent scheduling is unavailable.
native_audio_update:
        tst.b sfx_active
        beq .sync
        tst.b sfx_error
        beq .done
        bsr sfx_end
        addq.l #1,sfx_fallbacks
        bsr native_audio_open
.sync:
        lea sfx_current,a0
        bsr sfx_snapshot
        bra sfx_apply
.done:
        rts
        dc.b 'V2HZ'
        dc.l sfx_begin,sfx_end,sfx_publish,sfx_consume,sfx_active,sfx_current
        dc.l sfx_wakes,sfx_posts,sfx_played,sfx_drops,sfx_fallbacks
sfx_name: dc.b 'VK2 50Hz race audio',0
        even
        section sfx_work,bss
sfx_task: ds.l 23
sfx_stack: ds.l 2048
sfx_top:
sfx_parent: ds.l 1
sfx_bit: ds.l 1
sfx_mask: ds.l 1
sfx_port: ds.l 1
sfx_timer: ds.l 1
sfx_now: ds.l 2
sfx_deadline: ds.l 2
sfx_flags:
sfx_active: ds.b 1
sfx_stop: ds.b 1
sfx_error: ds.b 1
        ds.b 1
sfx_read: ds.b 1
sfx_write: ds.b 1
        even
sfx_ring: ds.b 128
sfx_current: ds.l 4
sfx_wakes: ds.l 1
sfx_posts: ds.l 1
sfx_played: ds.l 1
sfx_drops: ds.l 1
sfx_fallbacks: ds.l 1
        section code,code
