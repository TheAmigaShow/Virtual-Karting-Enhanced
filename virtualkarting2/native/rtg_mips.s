        section code,code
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
        move.l config+16,a0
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
mip_notice_off equ notice_off
mip_notice_on equ notice_strong
mip_notice_extra equ notice_extra
mip_notice_off2: incbin '../virtualkarting/work/filter-extra/notice-off2.bin'
mip_notice_on2: incbin '../virtualkarting/work/filter-extra/notice-on2.bin'
mip_notice_extra2: incbin '../virtualkarting/work/filter-extra/notice-extra2.bin'
rtg_ground_mip1:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 48(sp),a0
        move.l 52(sp),a1
        move.l 56(sp),a2
        move.l 60(sp),d0
        move.l 64(sp),d1
        move.l 68(sp),d2
        move.l 72(sp),d3
        cmp.l #2,76(sp)
        beq .low
        move.l 80(sp),d7
        subq.l #1,d7
        cnop 0,16
.full:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.l d5,d4
        lsr.l #2,d5
        and.l #$1ff00,d5
        lsr.l #1,d4
        and.l #255,d4
        or.l d4,d5
        move.b (a1,d5.l),(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.full
        bra .done
.low:
        move.l 80(sp),d7
        lsr.l #1,d7
        subq.l #1,d7
        move.l 84(sp),a4
        adda.l a0,a4
        cnop 0,16
.pair:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.l d5,d4
        lsr.l #2,d5
        and.l #$1ff00,d5
        lsr.l #1,d4
        and.l #255,d4
        or.l d4,d5
        move.b (a1,d5.l),d5
        move.b d5,d4
        lsl.w #8,d5
        move.b d4,d5
        move.w d5,(a4)+
        move.w d5,(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtg_ground_mip2:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 48(sp),a0
        move.l 52(sp),a1
        move.l 56(sp),a2
        move.l 60(sp),d0
        move.l 64(sp),d1
        move.l 68(sp),d2
        move.l 72(sp),d3
        cmp.l #2,76(sp)
        beq .low
        move.l 80(sp),d7
        subq.l #1,d7
        cnop 0,16
.full:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.l d5,d4
        lsr.l #4,d5
        and.l #$7f80,d5
        lsr.l #2,d4
        and.l #127,d4
        or.l d4,d5
        move.b (a1,d5.l),(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.full
        bra .done
.low:
        move.l 80(sp),d7
        lsr.l #1,d7
        subq.l #1,d7
        move.l 84(sp),a4
        adda.l a0,a4
        cnop 0,16
.pair:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.l d5,d4
        lsr.l #4,d5
        and.l #$7f80,d5
        lsr.l #2,d4
        and.l #127,d4
        or.l d4,d5
        move.b (a1,d5.l),d5
        move.b d5,d4
        lsl.w #8,d5
        move.b d4,d5
        move.w d5,(a4)+
        move.w d5,(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtg_ground_mip3:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 48(sp),a0
        move.l 52(sp),a1
        move.l 56(sp),a2
        move.l 60(sp),d0
        move.l 64(sp),d1
        move.l 68(sp),d2
        move.l 72(sp),d3
        cmp.l #2,76(sp)
        beq .low
        move.l 80(sp),d7
        subq.l #1,d7
        cnop 0,16
.full:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.l d5,d4
        lsr.l #6,d5
        and.l #$1fc0,d5
        lsr.l #3,d4
        and.l #63,d4
        or.l d4,d5
        move.b (a1,d5.l),(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.full
        bra .done
.low:
        move.l 80(sp),d7
        lsr.l #1,d7
        subq.l #1,d7
        move.l 84(sp),a4
        adda.l a0,a4
        cnop 0,16
.pair:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.l d5,d4
        lsr.l #6,d5
        and.l #$1fc0,d5
        lsr.l #3,d4
        and.l #63,d4
        or.l d4,d5
        move.b (a1,d5.l),d5
        move.b d5,d4
        lsl.w #8,d5
        move.b d4,d5
        move.w d5,(a4)+
        move.w d5,(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtg_ground_mip4:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 48(sp),a0
        move.l 52(sp),a1
        move.l 56(sp),a2
        move.l 60(sp),d0
        move.l 64(sp),d1
        move.l 68(sp),d2
        move.l 72(sp),d3
        cmp.l #2,76(sp)
        beq .low
        move.l 80(sp),d7
        subq.l #1,d7
        cnop 0,16
.full:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.l d5,d4
        lsr.l #8,d5
        and.l #$7e0,d5
        lsr.l #4,d4
        and.l #31,d4
        or.l d4,d5
        move.b (a1,d5.l),(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.full
        bra .done
.low:
        move.l 80(sp),d7
        lsr.l #1,d7
        subq.l #1,d7
        move.l 84(sp),a4
        adda.l a0,a4
        cnop 0,16
.pair:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.l d5,d4
        lsr.l #8,d5
        and.l #$7e0,d5
        lsr.l #4,d4
        and.l #31,d4
        or.l d4,d5
        move.b (a1,d5.l),d5
        move.b d5,d4
        lsl.w #8,d5
        move.b d4,d5
        move.w d5,(a4)+
        move.w d5,(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
