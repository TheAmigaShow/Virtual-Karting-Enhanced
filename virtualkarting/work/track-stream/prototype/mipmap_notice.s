; Transient confirmation only. No display/library calls; safe inside RTG lock.
        section mip_notice_meta,data
        dc.b 'VKMT'
        dc.l mip_notice_frames
        ifd RTG_VARIABLE
        dc.l mip_notice_rtg,rtgv_surface,rtgv_layout,rtgv_width,rtgv_height,rtgv_legacy_fast
        else
        dc.l mip_notice_aga,back_buffer,0,0,0,0
        endif
        dc.l session_phase
        dc.l tab_input_code,tab_state
        section code,code
        ifd RTG_VARIABLE
mip_notice_rtg:
        tst.w mip_notice_frames
        beq .return
        cmp.l #3,session_phase
        bne .return
        movem.l d0-d7/a0-a6,-(sp)
        subq.w #1,mip_notice_frames
        move.l rtgv_surface,a0
        move.l rtgv_layout+8,d4
        move.l rtgv_width,d5
        move.l rtgv_height,d6
        tst.b rtgv_legacy_fast
        beq .target
        move.l live_frame_config+16,a0
        move.l #320,d4
        move.l #320,d5
        move.l #200,d6
.target:
        move.l #128,d2
        moveq #9,d3
        lea mip_notice_off,a1
        tst.b mip_enabled
        beq .size
        lea mip_notice_on,a1
        cmp.b #2,mip_enabled
        bne .size
        lea mip_notice_extra,a1
.size:
        cmp.l #640,d5
        blo .place
        move.l #256,d2
        moveq #18,d3
        lea mip_notice_off2,a1
        tst.b mip_enabled
        beq .place
        lea mip_notice_on2,a1
        cmp.b #2,mip_enabled
        bne .place
        lea mip_notice_extra2,a1
.place:
        sub.l d2,d5
        lsr.l #1,d5
        sub.l d3,d6
        subq.l #4,d6
        mulu.l d4,d6
        adda.l d6,a0
        adda.l d5,a0
        subq.l #1,d3
.row:
        move.l a0,a2
        move.l d2,d1
        subq.l #1,d1
.pixel:
        move.b (a1)+,(a2)+
        dbra d1,.pixel
        adda.l d4,a0
        dbra d3,.row
        movem.l (sp)+,d0-d7/a0-a6
.return:
        rts
        else
mip_notice_aga:
        tst.w mip_notice_frames
        beq .return
        cmp.l #3,session_phase
        bne .return
        movem.l d0-d7/a0-a6,-(sp)
        subq.w #1,mip_notice_frames
        move.l back_buffer,a0
        adda.l #187*40+12,a0
        lea mip_notice_off_planar,a1
        tst.b mip_enabled
        beq .source
        lea mip_notice_on_planar,a1
        cmp.b #2,mip_enabled
        bne .source
        lea mip_notice_extra_planar,a1
.source:
        moveq #7,d7
.plane:
        move.l a0,a2
        moveq #8,d6
.row:
        move.l (a1)+,(a2)+
        move.l (a1)+,(a2)+
        move.l (a1)+,(a2)+
        move.l (a1)+,(a2)+
        adda.l #24,a2
        dbra d6,.row
        adda.l #8000,a0
        dbra d7,.plane
        movem.l (sp)+,d0-d7/a0-a6
.return:
        rts
        endif
        include 'work/filter-extra/notice.i'
