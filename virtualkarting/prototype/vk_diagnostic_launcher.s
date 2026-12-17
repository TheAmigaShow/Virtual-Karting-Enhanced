; Diagnostic launcher: retains original packed loader and memory allocation.
; Not the 1x1 game port. Supplied VK is never modified on disk.
        section code,code
start:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 4.w,a6
        lea dosname(pc),a1
        moveq #0,d0
        jsr -552(a6)
        tst.l d0
        beq launch_failed
        move.l d0,dosbase
        move.l d0,a6
        lea gamepath(pc),a0
        move.l a0,d1
        jsr -150(a6)
        tst.l d0
        beq close
        move.l d0,seglist
        lsl.l #2,d0
        move.l d0,a2
        addq.l #4,a2
        cmp.l #$4cdf6fff,$1de(a2)
        bne unload
        cmp.w #$4ed4,$1e2(a2)
        bne unload
        move.w #$4ef9,$1de(a2)
        lea unpacked(pc),a0
        move.l a0,$1e0(a2)
        move.l 4.w,a6
        jsr -636(a6)
        moveq #0,d0
        lea empty(pc),a0
        jsr (a2)
unload:
        move.l dosbase(pc),a6
        move.l seglist(pc),d1
        jsr -156(a6)
close:
        move.l dosbase(pc),a1
        move.l 4.w,a6
        jsr -414(a6)
launch_failed:
        moveq #0,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
unpacked:
        ; a4 is the unpacked main hunk, original registers are still stacked.
        lea $632c(a4),a0
        move.l a0,timing_resume
        move.w #$4ef9,$6320(a4)
        lea timing_clamp(pc),a0
        move.l a0,$6322(a4)
        move.l 4.w,a6
        jsr -636(a6)
        movem.l (sp)+,d0-d7/a0-a3/a5-a6
        jmp (a4)
; Entered by JMP while A7 may point at custom registers: no stack use.
; d0.b is the elapsed tick magnitude computed by the original code.
timing_clamp:
        extb.l d0
        ble.s .one
        cmp.l #8,d0
        ble.s .resume
.one:
        moveq #1,d0
.resume:
        jmp ([timing_resume])
timing_resume: dc.l 0
dosbase: dc.l 0
seglist: dc.l 0
dosname: dc.b 'dos.library',0
gamepath: dc.b 'PROGDIR:VK',0
empty: dc.b 0
