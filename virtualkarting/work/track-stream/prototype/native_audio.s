; audio.device owns Paula channels; all DMA samples reside in allocated Chip RAM.
; Original physics supplies period/volume. No audio interrupts or CIA takeover.
native_audio_open:
        movem.l d2-d7/a2-a6,-(sp)
        move.l #-1000,audio_status
        lea audio_last,a0
        moveq #3,d0
.invalidate:
        move.l #-1,(a0)+
        dbra d0,.invalidate
        move.l $4.w,a6
        move.l #42724,d0
        moveq #2,d1
        jsr -198(a6)                 ; AllocMem MEMF_CHIP
        move.l d0,audio_samples
        beq .done
        move.l d0,a1
        lea snapshot_h10,a0
        move.w #10680,d0
.copy_samples:
        move.l (a0)+,(a1)+
        dbra d0,.copy_samples
        jsr -666(a6)                 ; CreateMsgPort
        move.l d0,audio_port
        beq .done
        move.l d0,a0
        moveq #68,d0
        jsr -654(a6)                 ; CreateIORequest
        move.l d0,audio_master
        beq .done
        move.l d0,a1
        move.w #32,28(a1)            ; ADCMD_ALLOCATE
        move.b #64,30(a1)            ; ADIOF_NOWAIT
        move.l #audio_channel_mask,34(a1)
        move.l #1,38(a1)
        lea audio_device,a0
        moveq #0,d0
        moveq #0,d1
        jsr -444(a6)                 ; OpenDevice
        move.l d0,audio_status
        tst.l d0
        bne .done
        st audio_enabled
        lea audio_requests,a2
        moveq #4,d2
.clone:
        move.l audio_master,a0
        move.l a2,a1
        moveq #16,d0
.copy_io:
        move.l (a0)+,(a1)+
        dbra d0,.copy_io
        lea 68(a2),a2
        dbra d2,.clone
        lea audio_effect_requests,a2
        moveq #47,d2
.clone_effect:
        move.l audio_master,a0
        move.l a2,a1
        moveq #16,d0
.copy_effect_io:
        move.l (a0)+,(a1)+
        dbra d0,.copy_effect_io
        lea 68(a2),a2
        dbra d2,.clone_effect
        ; Three original looping samples, initially silent.
        moveq #0,d7
.loop_channel:
        cmp.l #2,d7
        beq .next_channel
        move.l d7,d0
        mulu.w #68,d0
        lea audio_requests,a1
        adda.l d0,a1
        moveq #1,d0
        lsl.l d7,d0
        move.l d0,24(a1)
        move.w #3,28(a1)             ; CMD_WRITE
        move.b #16,30(a1)            ; ADIOF_PERVOL
        move.l audio_samples,34(a1)
        move.l #$1ca6,38(a1)
        cmp.l #3,d7
        bne .engine
        add.l #$1ca6,34(a1)
        move.l #$b16,38(a1)
.engine:
        move.w #300,42(a1)
        clr.w 44(a1)
        clr.w 46(a1)                 ; loop indefinitely
        jsr -462(a6)                 ; SendIO
        lea audio_started,a0
        st (a0,d7.l)
.next_channel:
        addq.l #1,d7
        cmp.l #4,d7
        blt .loop_channel
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
native_audio_update:
        tst.b audio_enabled
        beq .return
        movem.l d2-d7/a2-a6,-(sp)
        move.l $4.w,a6
        moveq #0,d6
        cmp.l #3,session_phase
        bne .gate
        tst.b flyover_active
        bne .gate
        moveq #-1,d6
.gate:
        moveq #0,d7
.channel:
        cmp.l #2,d7
        beq .next
        move.l d7,d0
        lsl.l #4,d0
        lea live_hardware+$a0,a0
        adda.l d0,a0
        moveq #0,d2
        move.w 6(a0),d2
        cmp.w #124,d2
        bhs .period
        move.w #300,d2
.period:
        moveq #0,d3
        tst.l d6
        beq .volume
        move.w 8(a0),d3
        cmp.w #64,d3
        bls .volume
        moveq #64,d3
.volume:
        lea audio_last,a0
        move.l d7,d0
        lsl.l #2,d0
        adda.l d0,a0
        cmp.w (a0),d2
        bne .change
        cmp.w 2(a0),d3
        beq .next
.change:
        move.w d2,(a0)
        move.w d3,2(a0)
        lea audio_control,a1
        moveq #1,d0
        lsl.l d7,d0
        move.l d0,24(a1)
        move.w #12,28(a1)            ; ADCMD_PERVOL
        clr.b 30(a1)
        move.w d2,42(a1)
        move.w d3,44(a1)
        jsr -456(a6)                 ; DoIO: immediate period/volume update
        addq.l #1,audio_updates
.next:
        addq.l #1,d7
        cmp.l #4,d7
        blt .channel
        tst.l d6
        bne .effects
        bsr native_audio_stop_effect
        clr.b audio_effect_pending
        bra .done
.effects:
        tst.b audio_effect_pending
        beq .done
        clr.b audio_effect_pending
        tst.l d6
        beq .done
        bsr native_audio_stop_effect
        move.l audio_effect_table,a3
        move.l (a3),d5
        cmp.l #48,d5
        bhi .done
        tst.l d5
        ble .done
        move.l d5,audio_effect_count
        lea 16(a3),a3
        lea audio_effect_requests,a2
        subq.l #1,d5
.queue_effect:
        move.l #4,24(a2)
        move.w #3,28(a2)
        move.b #16,30(a2)
        move.l (a3)+,d0
        sub.l #snapshot_h10,d0
        add.l audio_samples,d0
        move.l d0,34(a2)
        move.l (a3)+,38(a2)
        move.l (a3)+,d0
        move.w d0,42(a2)
        move.l (a3)+,d0
        move.w d0,44(a2)
        move.w #1,46(a2)
        move.l a2,a1
        jsr -462(a6)
        lea 68(a2),a2
        dbra d5,.queue_effect
        addq.l #1,audio_effects
.done:
        movem.l (sp)+,d2-d7/a2-a6
.return:
        rts
; Called by JMP while original A7 is the hardware proxy. Do not use the stack.
native_audio_effect:
        move.w d2,live_hardware+$9a
        move.l a0,audio_effect_table
        st audio_effect_pending
        jmp snapshot_main+$9240
native_audio_best_lap:
        move.w d3,live_hardware+$9a
        move.l a0,audio_effect_table
        st audio_effect_pending
        jmp snapshot_main+$8b58
native_audio_off_track:
        move.w d2,live_hardware+$9a
        move.l a0,audio_effect_table
        st audio_effect_pending
        jmp snapshot_main+$9ad8
native_audio_stop_effect:
        move.l audio_effect_count,d4
        beq .done
        clr.l audio_effect_count
        lea audio_effect_requests,a4
        subq.l #1,d4
.loop:
        move.l a4,a1
        jsr -480(a6)
        move.l a4,a1
        jsr -474(a6)
        lea 68(a4),a4
        dbra d4,.loop
.done:
        rts
native_audio_close:
        movem.l d2-d7/a2-a6,-(sp)
        move.l $4.w,a6
        tst.b audio_enabled
        beq .request
        bsr native_audio_stop_effect
        moveq #0,d7
.abort:
        lea audio_started,a0
        tst.b (a0,d7.l)
        beq .next
        move.l d7,d0
        mulu.w #68,d0
        lea audio_requests,a2
        adda.l d0,a2
        move.l a2,a1
        jsr -480(a6)
        move.l a2,a1
        jsr -474(a6)
.next:
        lea audio_started,a0
        clr.b (a0,d7.l)
        addq.l #1,d7
        cmp.l #4,d7
        blt .abort
        move.l audio_master,a1
        jsr -450(a6)                 ; CloseDevice releases allocated channels
        clr.b audio_enabled
.request:
        move.l audio_master,d0
        beq .port
        move.l d0,a0
        jsr -660(a6)
        clr.l audio_master
.port:
        move.l audio_port,d0
        beq .samples
        move.l d0,a0
        jsr -672(a6)
        clr.l audio_port
.samples:
        move.l audio_samples,d0
        beq .done
        move.l d0,a1
        move.l #42724,d0
        jsr -210(a6)
        clr.l audio_samples
.done:
        clr.b audio_effect_pending
        movem.l (sp)+,d2-d7/a2-a6
        rts
        dc.b 'VKAU'
        dc.l audio_status,audio_updates,audio_effects,audio_effect_pending,live_hardware
        dc.l native_audio_open,native_audio_update,native_audio_close
        section audio_workspace,bss
audio_samples: ds.l 1
audio_master: ds.l 1
audio_port: ds.l 1
audio_enabled: ds.b 1
audio_effect_pending: ds.b 1
audio_started: ds.b 4
        even
audio_last: ds.l 4
audio_requests: ds.b 272
audio_control: ds.b 68
audio_effect_requests: ds.b 3264
audio_effect_count: ds.l 1
audio_effect_table: ds.l 1
        section audio_data,data
audio_status: dc.l -1000
audio_updates: dc.l 0
audio_effects: dc.l 0
audio_channel_mask: dc.b 15
audio_device: dc.b 'audio.device',0
        even
        section code,code
