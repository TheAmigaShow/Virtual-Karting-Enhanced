; Diagnostic-only scene boundaries; no timers or writes in pixel/row loops.
; VKPS v1: four 32-byte banks: 1x1/2x2 perspective, 1x1/2x2 overhead.
; Each bank: frames, ground_us, sky_us, objects_us, affine_us,
; ground_rows, sky_rows, submitted_objects. Ground includes row setup/division.
        section code,code
        dc.b 'VKSP'
        dc.l scene_profile_begin,scene_profile_sky,scene_profile_objects,scene_profile_end
        dc.l scene_profile_data,scene_division_data,scene_division_benchmark
        dc.l profile_begin,clock_enabled,clock_base,profile_active
        dc.l vk_row1x1,vk_row_low,vk_row_steps
        ifd GROUND_FAST
        dc.l vk_span1x1_fast,vk_span_low
        else
        dc.l vk_span1x1_mapped,vk_span_low
        endif
        dc.l live_sky_row,live_sky_row_low,scale_1x1_topdown_mapped,scale_low_topdown_mapped
        dc.l affine_clipped1x1,affine_low,race_frame1x1
        dc.l scene_div_full,scene_div_full_control,scene_div_low,scene_div_low_control
scene_profile_begin:
        movem.l d0-d7/a0-a6,-(sp)
        clr.b scene_profile_active
        clr.b scene_profile_sky_started
        tst.b profile_active
        beq .done
        tst.b flyover_active
        bne .done
        cmp.l #3,session_phase
        bne .done
        st scene_profile_active
        moveq #0,d0
        move.b resolution_active,d0
        move.l #200,d1
        lsr.l d0,d1
        move.l d1,scene_profile_rows
        move.l d1,scene_profile_ground_rows
        move.l d0,d2
        move.b live_affine_mode,scene_profile_affine
        beq .perspective
        addq.l #2,d0
        bra .bank
.perspective:
        mulu.w #52,d2
        lea scene_division_data+8,a1
        adda.l d2,a1
        move.l a1,scene_division_bank
        move.l d1,(a1)
        move.l (a3),a0
        move.l (a0),4(a1)
        move.l 12(a0),8(a1)
.bank:
        lsl.l #5,d0
        lea scene_profile_data+8,a0
        adda.l d0,a0
        move.l a0,scene_profile_bank
        bsr profile_now
        move.l d0,scene_profile_last
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
; First sky row only. d6 is the doubled original logical row offset.
scene_profile_sky:
        movem.l d0-d7/a0-a6,-(sp)
        st scene_profile_sky_started
        tst.b scene_profile_active
        beq .done
        move.l d6,d1
        tst.b resolution_active
        beq .rows
        lsr.l #1,d1
.rows:
        move.l d1,scene_profile_ground_rows
        move.l scene_division_bank,a0
        move.l d1,(a0)
        bsr profile_now
        move.l d0,d1
        sub.l scene_profile_last,d1
        move.l d0,scene_profile_last
        move.l scene_profile_bank,a0
        add.l d1,4(a0)
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
scene_profile_objects:
        movem.l d0-d7/a0-a6,-(sp)
        tst.b scene_profile_active
        beq .done
        bsr profile_now
        move.l d0,d1
        sub.l scene_profile_last,d1
        move.l d0,scene_profile_last
        move.l scene_profile_bank,a0
        tst.b scene_profile_affine
        bne .affine
        move.l scene_profile_ground_rows,d2
        add.l d2,20(a0)
        move.l scene_profile_rows,d3
        sub.l d2,d3
        add.l d3,24(a0)
        tst.b scene_profile_sky_started
        beq .ground
        add.l d1,8(a0)
        bra .objects
.ground:
        add.l d1,4(a0)
        bra .objects
.affine:
        add.l d1,16(a0)
.objects:
        move.l 40(a3),d1
        add.l d1,28(a0)
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
scene_profile_end:
        movem.l d0-d7/a0-a6,-(sp)
        tst.b scene_profile_active
        beq .done
        bsr profile_now
        sub.l scene_profile_last,d0
        move.l scene_profile_bank,a0
        add.l d0,12(a0)
        addq.l #1,(a0)
        clr.b scene_profile_active
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts

; Replay the final perspective frame's row inputs only after gameplay ends.
; Four paired batches of 1024 repetitions. Control uses the exact same arithmetic
; and loop, replacing only DIVS.L with NOP. Net time estimates incremental DIVS
; cost in this warmed microbenchmark, not an in-frame hardware cycle count.
; VKPD v1: two banks of 13 longs: rows, signed horizon, signed height numerator,
; repeats per batch, batch pairs, then four (divide_us, control_us) pairs.
scene_division_benchmark:
        movem.l d0-d7/a0-a6,-(sp)
        tst.b clock_enabled
        beq .done
        lea scene_division_data+8,a3
        lea scene_div_full,a4
        lea scene_div_full_control,a5
        move.l #1,scene_division_step
        bsr .mode
        lea scene_division_data+60,a3
        lea scene_div_low,a4
        lea scene_div_low_control,a5
        move.l #2,scene_division_step
        bsr .mode
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
.mode:
        tst.l (a3)
        beq .return
        move.l 4(a3),scene_division_camera
        move.l 8(a3),scene_division_camera+12
        move.l #1024,12(a3)
        move.l #4,16(a3)
        ; Warm both paths before recording; alternate AB/BA batch order.
        move.l a4,a2
        bsr .timed
        move.l a5,a2
        bsr .timed
        lea 20(a3),a1
        moveq #3,d5
.pair:
        move.l d5,-(sp)
        btst #0,d5
        beq .control_first
        move.l a4,a2
        bsr .timed
        move.l d0,(a1)+
        move.l a5,a2
        bsr .timed
        move.l d0,(a1)+
        bra .pair_done
.control_first:
        move.l a5,a2
        bsr .timed
        move.l d0,4(a1)
        move.l a4,a2
        bsr .timed
        move.l d0,(a1)
        addq.l #8,a1
.pair_done:
        move.l (sp)+,d5
        dbra d5,.pair
.return:
        rts
.timed:
        movem.l d1-d7/a0-a1/a3-a6,-(sp)
        bsr profile_now
        move.l d0,-(sp)
        lea scene_division_camera,a0
        move.l scene_division_step,d1
        move.l #1023,d7
.repeat:
        move.l (a3),d6
        subq.l #1,d6
        move.l #-98,d4
.row:
        move.l d4,d0
        jsr (a2)
        add.l d1,d4
        dbra d6,.row
        dbra d7,.repeat
        bsr profile_now
        sub.l (sp)+,d0
        movem.l (sp)+,d1-d7/a0-a1/a3-a6
        rts

; Generated copies of the exact pre-step quotient arithmetic in row1x1.s.
        include 'scene_division_kernels.s'
scene_profile_name: dc.b 'PROGDIR:scene-costs.bin',0
        even
scene_profile_data: dc.b 'VKPS'
        dc.l 1
        dcb.l 32,0
scene_division_name: dc.b 'PROGDIR:division-costs.bin',0
        even
scene_division_data: dc.b 'VKPD'
        dc.l 1
        dcb.l 26,0
scene_profile_bank: dc.l 0
scene_profile_last: dc.l 0
scene_profile_rows: dc.l 0
scene_profile_ground_rows: dc.l 0
scene_division_bank: dc.l 0
scene_division_step: dc.l 0
scene_division_camera: dcb.l 5,0
scene_profile_active: dc.b 0
scene_profile_sky_started: dc.b 0
scene_profile_affine: dc.b 0
        even
