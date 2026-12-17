        section mip_data,data
        dc.b 'VKMP'
        dc.l mip_enabled,session_input,vk_span1x1_fast,vk_span_low,mip_texture,flyover_active
        ifd RTG_VARIABLE
        dc.l rtg_ground_cached
        else
        dc.l 0
        endif
mip_enabled: dc.b 2
        even
mip_notice_frames: dc.w 0
mip_texture: dc.l mip_buffer
        section code,code
mip_select:
        move.l d7,d2
        bpl .x
        neg.l d2
.x:
        move.l d6,d3
        bpl .y
        neg.l d3
.y:
        lsl.l #7,d3
        cmp.l d3,d2
        bhs .max
        move.l d3,d2
.max:
        tst.l d4
        bne .low
        lsr.l #1,d2
.low:
        cmp.b #2,mip_enabled
        beq .extra
        moveq #0,d3
        cmp.l #$10000,d2
        blo .selected
        moveq #1,d3
        cmp.l #$20000,d2
        blo .selected
        moveq #2,d3
        bra .selected
.extra:
        moveq #0,d3
        cmp.l #43691,d2
        blo .selected
        moveq #1,d3
        cmp.l #87382,d2
        blo .selected
        moveq #2,d3
        cmp.l #174763,d2
        blo .selected
        moveq #3,d3
        cmp.l #349526,d2
        blo .selected
        moveq #4,d3
.selected:
        rts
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
        move.l d0,d4
        swap d4
        ext.l d4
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
        move.l d0,d4
        swap d4
        ext.l d4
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
        move.l d0,d4
        swap d4
        ext.l d4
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
        move.l d0,d4
        swap d4
        ext.l d4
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
        move.l d0,d4
        swap d4
        ext.l d4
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
        move.l d0,d4
        swap d4
        ext.l d4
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
        move.l d0,d4
        swap d4
        ext.l d4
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
        move.l d0,d4
        swap d4
        ext.l d4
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
        section mip_state,bss
mip_native_allowed: ds.l 1
        section mip_assets,bss
mip_buffer: ds.b 174080
