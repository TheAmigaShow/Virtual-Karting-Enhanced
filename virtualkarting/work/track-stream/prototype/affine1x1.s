; 68030 affine flyover renderer. No hardware access; normal CPU stack.
; a0 -> nine longs: row X/Y, column X/Y steps, row X/Y steps,
; texture (512x1024), destination (320x200), palette LUT256.
; affine_clipped1x1 appends four longs: left, top, width, height in old pixels.
; Internal caller supplies a valid rectangle within 160x100. Non-reentrant.
; The original independently quantizes row and column accumulators. Preserve
; those sample positions; insert half steps instead of doubling old pixels.
        section code,code
        dc.l affine_frame1x1,affine_clipped1x1
affine_frame1x1:
        movem.l d2-d7/a2-a6,-(sp)
        moveq #0,d2
        moveq #0,d3
        move.l #160,d4
        move.l #100,d5
        bra affine_begin
affine_clipped1x1:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 36(a0),d2
        move.l 40(a0),d3
        move.l 44(a0),d4
        move.l 48(a0),d5
affine_begin:
        move.l a0,a6
        move.l d4,affine_width
        add.l d5,d5
        move.l d5,affine_rows
        move.l 28(a6),a0
        ; Clear only the borders, using the palette's mapped original zero.
        ; d2/d3 = left/top in original pixels, d4/d5 = width/original-height*2.
        movem.l d2-d5,-(sp)
        add.l d2,d2
        add.l d3,d3
        add.l d4,d4
        add.l d3,d5
        move.l 32(a6),a1
        moveq #0,d1
        move.b (a1),d1
        moveq #0,d0
.border_row:
        move.l #320,d6
        cmp.l d3,d0
        blt .border_full
        cmp.l d5,d0
        bge .border_full
        move.l d2,d6
        bsr affine_fill
        adda.l d4,a0
        move.l #320,d6
        sub.l d2,d6
        sub.l d4,d6
.border_full:
        bsr affine_fill
        addq.l #1,d0
        cmp.l #200,d0
        blt .border_row
        movem.l (sp)+,d2-d5
        mulu.w #640,d3
        add.l d2,d2
        add.l d2,d3
        move.l 28(a6),a0
        adda.l d3,a0
        moveq #0,d0
.row:
        movem.l d0/a0,-(sp)
        move.l d0,d2
        lsr.l #1,d2
        move.l 16(a6),d3
        muls.l d2,d3
        add.l (a6),d3
        move.l 20(a6),d4
        muls.l d2,d4
        add.l 4(a6),d4
        btst #0,d0
        beq .row_ready
        move.l 16(a6),d2
        asr.l #1,d2
        add.l d2,d3
        move.l 20(a6),d2
        asr.l #1,d2
        add.l d2,d4
.row_ready:
        swap d3
        ext.l d3
        move.l d3,a2
        and.l #$7fe00,d4
        move.l d4,a3
        move.l 24(a6),a1
        move.l 32(a6),a5
        move.l 8(a6),d7
        move.l 12(a6),d6
        moveq #0,d4
        moveq #0,d5
        move.l affine_width,d0
        subq.l #1,d0
.pixel:
        add.l d7,d4
        add.l d6,d5
        move.l d4,d2
        move.l d5,d3
        bsr .sample
        move.l d7,d2
        asr.l #1,d2
        add.l d4,d2
        move.l d6,d3
        asr.l #1,d3
        add.l d5,d3
        bsr .sample
        dbra d0,.pixel
        movem.l (sp)+,d0/a0
        adda.l #320,a0
        addq.l #1,d0
        cmp.l affine_rows,d0
        blt .row
        movem.l (sp)+,d2-d7/a2-a6
        rts
.sample:
        swap d2
        ext.l d2
        and.l #$fffffe00,d3
        add.l d3,d2
        add.l a2,d2
        add.l a3,d2
        and.l #$7ffff,d2
        moveq #0,d1
        move.b (a1,d2.l),d1
        move.b (a5,d1.w),(a0)+
        rts

affine_fill:
        tst.l d6
        beq .done
        subq.l #1,d6
.loop:
        move.b d1,(a0)+
        dbra d6,.loop
.done:
        rts
        section affine_work,bss
affine_width: ds.l 1
affine_rows: ds.l 1
