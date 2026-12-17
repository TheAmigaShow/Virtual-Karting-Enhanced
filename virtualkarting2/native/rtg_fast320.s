; 68030 C ABI fixed-width spans. Geometry stays in the native renderer;
; pixel loops use additions, masks and palette lookups, no per-pixel division.
        section code,code
rtg_ground320:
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
        move.w #319,d7
        cnop 0,16
.full:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        moveq #0,d4
        move.b (a1,d5.l),d4
        move.b (a2,d4.w),(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.full
        bra .done
.low:
        move.w #159,d7
        cnop 0,16
.pair:
        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5
        moveq #0,d4
        move.b (a1,d5.l),d4
        move.b (a2,d4.w),d5
        move.b d5,d4
        lsl.w #8,d5
        move.b d4,d5
        move.w d5,320(a0)
        move.w d5,(a0)+
        sub.l d2,d0
        sub.l d3,d1
        dbra d7,.pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtg_sky320:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 48(sp),a0
        move.l 52(sp),a1
        move.l 56(sp),a2
        move.l 60(sp),d2
        move.l 64(sp),a3
        cmp.l #2,68(sp)
        beq .low
        move.w #319,d7
.full:
        move.l (a2)+,d0
        add.l d2,d0
        and.l #511,d0
        moveq #0,d1
        move.b (a1,d0.l),d1
        move.b (a3,d1.w),(a0)+
        dbra d7,.full
        bra .done
.low:
        move.w #159,d7
.pair:
        move.l (a2),d0
        addq.l #8,a2
        add.l d2,d0
        and.l #511,d0
        moveq #0,d1
        move.b (a1,d0.l),d1
        move.b (a3,d1.w),d0
        move.b d0,d1
        lsl.w #8,d0
        move.b d1,d0
        move.w d0,320(a0)
        move.w d0,(a0)+
        dbra d7,.pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtg_flat320:
        move.l 4(sp),a0
        move.l 8(sp),d0
        move.b d0,d1
        lsl.w #8,d0
        move.b d1,d0
        move.w d0,d1
        swap d0
        move.w d1,d0
        moveq #79,d1
        cmp.l #2,12(sp)
        bne .fill
        move.w #159,d1
.fill:
        move.l d0,(a0)+
        dbra d1,.fill
        rts
rtg_affine320:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 48(sp),a0
        move.l 52(sp),a1
        move.l 56(sp),a2
        move.l 60(sp),d6
        move.l 64(sp),d0
        move.l 68(sp),d1
        move.l 72(sp),d2
        move.l 76(sp),d3
        move.l 80(sp),d7
        subq.l #1,d7
        cmp.l #2,84(sp)
        beq .low
        cnop 0,16
.full:
        move.l d0,d4
        swap d4
        ext.l d4
        move.l d1,d5
        and.l #$fffffe00,d5
        add.l d6,d5
        add.l d4,d5
        and.l #$7ffff,d5
        moveq #0,d4
        move.b (a1,d5.l),d4
        move.b (a2,d4.w),(a0)+
        add.l d2,d0
        add.l d3,d1
        dbra d7,.full
        bra .done
.low:
        add.l d2,d2
        add.l d3,d3
        move.l 88(sp),a3
.pair:
        move.l d0,d4
        swap d4
        ext.l d4
        move.l d1,d5
        and.l #$fffffe00,d5
        add.l d6,d5
        add.l d4,d5
        and.l #$7ffff,d5
        moveq #0,d4
        move.b (a1,d5.l),d4
        move.b (a2,d4.w),d5
        move.b d5,(a0)
        cmpa.l #0,a3
        beq .bottom0
        move.b d5,320(a0)
.bottom0:
        addq.l #1,a0
        subq.l #1,d7
        bmi .done
        move.b d5,(a0)
        cmpa.l #0,a3
        beq .bottom1
        move.b d5,320(a0)
.bottom1:
        addq.l #1,a0
        add.l d2,d0
        add.l d3,d1
        subq.l #1,d7
        bpl .pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts

; Variable-width spans; caller handles odd edges via scalar fallback.
rtg_ground_span:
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
        moveq #0,d4
        move.b (a1,d5.l),d4
        move.b (a2,d4.w),(a0)+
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
        moveq #0,d4
        move.b (a1,d5.l),d4
        move.b (a2,d4.w),d5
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
rtg_ground_cached_original:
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
rtg_sky_span:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 48(sp),a0
        move.l 52(sp),a1
        ; Successive output rows often sample the same curved panorama.
        ; Projection, LUT and step are constant within this background pass.
        move.l 72(sp),d7
        move.l d7,d0
        and.l #15,d0
        bne .sample
        cmpa.l previous_panorama,a1
        bne .new
        move.l sampled_line,a2
        lsr.l #4,d7
        subq.w #1,d7
        cmp.l #2,68(sp)
        beq .repeat2
.repeat1:
        rept 4
        move.l (a2)+,(a0)+
        endr
        dbra d7,.repeat1
        bra .done
.repeat2:
        move.l 76(sp),a4
        adda.l a0,a4
.repeatpair:
        rept 4
        move.l (a2)+,d0
        move.l d0,(a0)+
        move.l d0,(a4)+
        endr
        dbra d7,.repeatpair
        bra .done
.new:
        move.l a1,previous_panorama
        move.l a0,sampled_line
.sample:
        move.l 56(sp),a2
        move.l 60(sp),d2
        move.l 64(sp),a3
        cmp.l #2,68(sp)
        beq .low
        move.l 72(sp),d7
        subq.l #1,d7
.full:
        move.l (a2)+,d0
        add.l d2,d0
        and.l #511,d0
        moveq #0,d1
        move.b (a1,d0.l),d1
        move.b (a3,d1.w),(a0)+
        dbra d7,.full
        bra .done
.low:
        move.l 72(sp),d7
        lsr.l #1,d7
        subq.l #1,d7
        move.l 76(sp),a4
        adda.l a0,a4
.pair:
        move.l (a2),d0
        addq.l #8,a2
        add.l d2,d0
        and.l #511,d0
        moveq #0,d1
        move.b (a1,d0.l),d1
        move.b (a3,d1.w),d0
        move.b d0,d1
        lsl.w #8,d0
        move.b d1,d0
        move.w d0,(a4)+
        move.w d0,(a0)+
        dbra d7,.pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts

previous_panorama: dc.l 0
sampled_line: dc.l 0
rtg_affine_span:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 92(sp),a4
        move.l 48(sp),a0
        move.l 52(sp),a1
        move.l 56(sp),a2
        move.l 60(sp),d6
        move.l 64(sp),d0
        move.l 68(sp),d1
        move.l 72(sp),d2
        move.l 76(sp),d3
        move.l 80(sp),d7
        subq.l #1,d7
        cmp.l #2,84(sp)
        beq .low
        cnop 0,16
.full:
        move.l d0,d4
        swap d4
        ext.l d4
        move.l d1,d5
        and.l #$fffffe00,d5
        add.l d6,d5
        add.l d4,d5
        and.l #$7ffff,d5
        moveq #0,d4
        move.b (a1,d5.l),d4
        move.b (a2,d4.w),(a0)+
        add.l d2,d0
        add.l d3,d1
        dbra d7,.full
        bra .done
.low:
        add.l d2,d2
        add.l d3,d3
        move.l 88(sp),a3
.pair:
        move.l d0,d4
        swap d4
        ext.l d4
        move.l d1,d5
        and.l #$fffffe00,d5
        add.l d6,d5
        add.l d4,d5
        and.l #$7ffff,d5
        moveq #0,d4
        move.b (a1,d5.l),d4
        move.b (a2,d4.w),d5
        move.b d5,(a0)
        cmpa.l #0,a3
        beq .bottom0
        move.b d5,(a0,a4.l)
.bottom0:
        addq.l #1,a0
        subq.l #1,d7
        bmi .done
        move.b d5,(a0)
        cmpa.l #0,a3
        beq .bottom1
        move.b d5,(a0,a4.l)
.bottom1:
        addq.l #1,a0
        add.l d2,d0
        add.l d3,d1
        subq.l #1,d7
        bpl .pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts

rtg_affine_cached:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 92(sp),a4
        move.l 48(sp),a0
        move.l 52(sp),a1
        move.l 56(sp),a2
        move.l 60(sp),d6
        move.l 64(sp),d0
        move.l 68(sp),d1
        move.l 72(sp),d2
        move.l 76(sp),d3
        move.l 80(sp),d7
        subq.l #1,d7
        cmp.l #2,84(sp)
        beq .low
        cnop 0,16
.full:
        move.l d0,d4
        swap d4
        ext.l d4
        move.l d1,d5
        and.l #$fffffe00,d5
        add.l d6,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.b (a1,d5.l),(a0)+
        add.l d2,d0
        add.l d3,d1
        dbra d7,.full
        bra .done
.low:
        add.l d2,d2
        add.l d3,d3
        move.l 88(sp),a3
.pair:
        move.l d0,d4
        swap d4
        ext.l d4
        move.l d1,d5
        and.l #$fffffe00,d5
        add.l d6,d5
        add.l d4,d5
        and.l #$7ffff,d5
        move.b (a1,d5.l),d5
        move.b d5,(a0)
        cmpa.l #0,a3
        beq .bottom0
        move.b d5,(a0,a4.l)
.bottom0:
        addq.l #1,a0
        subq.l #1,d7
        bmi .done
        move.b d5,(a0)
        cmpa.l #0,a3
        beq .bottom1
        move.b d5,(a0,a4.l)
.bottom1:
        addq.l #1,a0
        add.l d2,d0
        add.l d3,d1
        subq.l #1,d7
        bpl .pair
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts


; R6: source-index-zero transparent row, palette black remains opaque.
rtg_masked_row:
        movem.l d2-d3/a2,-(sp)
        move.l 16(sp),a0
        move.l 20(sp),a1
        move.l 24(sp),a2
        move.l 28(sp),d2
        moveq #0,d0
        subq.l #1,d2
        bmi .done
.loop:
        move.b (a1)+,d0
        beq .skip
        move.b (a2,d0.w),(a0)
.skip:
        addq.l #1,a0
        dbra d2,.loop
.done:
        movem.l (sp)+,d2-d3/a2
        rts
; R6: one fully clipped HUD row; source is two 64-bit planes.
rtg_hud_row:
        movem.l d2-d6/a2-a3,-(sp)
        move.l 32(sp),a0
        move.l 36(sp),a1
        move.l 40(sp),a2
        moveq #7,d6
.byte:
        moveq #0,d2
        moveq #0,d3
        move.b (a1)+,d2
        move.b 7(a1),d3
        move.l d2,d0
        or.l d3,d0
        beq .empty
        moveq #7,d5
.pixel:
        moveq #0,d0
        btst d5,d2
        beq .plane1
        moveq #1,d0
.plane1:
        btst d5,d3
        beq .store
        addq.l #2,d0
.store:
        tst.b d0
        beq .skip
        move.b (a2,d0.w),(a0)
.skip:
        addq.l #1,a0
        dbra d5,.pixel
        bra .next
.empty:
        addq.l #8,a0
.next:
        dbra d6,.byte
        movem.l (sp)+,d2-d6/a2-a3
        rts

        section code,code
rtg_ground_cached:
        tst.b mip_enabled
        beq rtg_ground_cached_original
        move.l 24(sp),d0
        bpl .x
        neg.l d0
.x:
        move.l 28(sp),d1
        bpl .y
        neg.l d1
.y:
        lsl.l #7,d1
        cmp.l d1,d0
        bhs .max
        move.l d1,d0
.max:
        cmp.b #2,mip_enabled
        beq .extra
        moveq #0,d1
        cmp.l #$10000,d0
        blo .selected
        moveq #1,d1
        cmp.l #$20000,d0
        blo .selected
        moveq #2,d1
        bra .selected
.extra:
        moveq #0,d1
        cmp.l #43691,d0
        blo .selected
        moveq #1,d1
        cmp.l #87382,d0
        blo .selected
        moveq #2,d1
        cmp.l #174763,d0
        blo .selected
        moveq #3,d1
        cmp.l #349526,d0
        blo .selected
        moveq #4,d1
.selected:
        tst.l d1
        beq rtg_ground_cached_original
        move.l mip_texture,a0
        cmp.l #1,d1
        beq .level1
        cmp.l #2,d1
        beq .level2
        cmp.l #3,d1
        beq .level3
        bra .level4
.level1:
        move.l a0,8(sp)
        bra rtg_ground_mip1
.level2:
        adda.l #131072,a0
        move.l a0,8(sp)
        bra rtg_ground_mip2
.level3:
        adda.l #163840,a0
        move.l a0,8(sp)
        bra rtg_ground_mip3
.level4:
        adda.l #172032,a0
        move.l a0,8(sp)
        bra rtg_ground_mip4
