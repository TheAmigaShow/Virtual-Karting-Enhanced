; Isolated AROS visual probe: Kalms C2P and direct 320x200x8 AGA Copper.
; Temporarily blanks the OS view; restores it after 1800 vertical blanks.
; This is a static track crop, not the game renderer or a game patch.
BPLX equ 320
BPLY equ 200
BPLSIZE equ 8000
        section code,code
start:
        movem.l d2-d7/a2-a6,-(sp)
        move.l $4.w,a6
        lea dosname(pc),a1
        moveq #0,d0
        jsr -552(a6)
        tst.l d0
        beq fail_no_dos
        move.l d0,a6
        lea inputname(pc),a0
        move.l a0,d1
        move.l #1005,d2
        jsr -30(a6)
        tst.l d0
        beq test_failed
        move.l d0,d7
        move.l d0,d1
        lea chunky,a0
        move.l a0,d2
        move.l #64000,d3
        jsr -42(a6)
        move.l d0,d6
        move.l d7,d1
        jsr -36(a6)
        cmp.l #64000,d6
        bne test_failed
        move.l #320,d0
        move.l #200,d1
        moveq #0,d3
        jsr c2p1x1_8_c5_030_init
        lea chunky,a0
        lea planar,a1
        jsr c2p1x1_8_c5_030
        lea outputname(pc),a0
        move.l a0,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq test_failed
        move.l d0,d7
        move.l d0,d1
        lea planar,a0
        move.l a0,d2
        move.l #64000,d3
        jsr -48(a6)
        move.l d0,d6
        move.l d7,d1
        jsr -36(a6)
        cmp.l #64000,d6
        bne test_failed
        bsr display_test
        moveq #0,d7
        bra close_dos
test_failed:
        moveq #20,d7
close_dos:
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
        move.l d7,d0
        bra finish
fail_no_dos:
        moveq #20,d0
finish:
        movem.l (sp)+,d2-d7/a2-a6
        rts
display_test:
        movem.l d2-d7/a2-a6,-(sp)
        move.l $4.w,a6
        lea graphicsname(pc),a1
        moveq #0,d0
        jsr -552(a6)
        tst.l d0
        beq .done
        move.l d0,a6
        move.l 34(a6),a5
        sub.l a1,a1
        jsr -222(a6)
        jsr -270(a6)
        jsr -270(a6)
        lea planar,a0
        lea copper_planes+2,a1
        moveq #7,d7
.planes:
        move.l a0,d0
        move.w d0,4(a1)
        swap d0
        move.w d0,(a1)
        add.l #8000,a0
        addq.l #8,a1
        dbra d7,.planes
        lea $dff000,a4
        move.w 2(a4),d6
        move.w #$0320,$96(a4)
        move.l #copper,$80(a4)
        move.w #0,$88(a4)
        move.w #$8380,$96(a4)
        move.w #1799,d7
.frames:
        jsr -270(a6)
        dbra d7,.frames
        move.w #$0320,$96(a4)
        move.l a5,a1
        jsr -222(a6)
        jsr -270(a6)
        jsr -270(a6)
        or.w #$8000,d6
        move.w d6,$96(a4)
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
graphicsname: dc.b 'graphics.library',0
        even
dosname: dc.b 'dos.library',0
inputname: dc.b 'PROGDIR:input.chunky',0
outputname: dc.b 'PROGDIR:output.planar',0
        even
        include 'normal/c2p1x1_8_c5_030.s'
        section bss,bss
chunky: ds.b 64032
        section chip,bss_c
planar: ds.b 64000

        section copper_data,data_c
copper:
        dc.w $100,$0210,$102,0,$104,0,$106,0
        ; Explicit display window and sprite/palette state, independent of OS screen.
        dc.w $108,0,$10a,0,$1fc,0,$1e4,0,$10c,$0011
        dc.w $08e,$2c81,$090,$f4c1,$092,$38,$094,$d0
copper_planes:
        dc.w $0e0,0,$0e2,0
        dc.w $0e4,0,$0e6,0
        dc.w $0e8,0,$0ea,0
        dc.w $0ec,0,$0ee,0
        dc.w $0f0,0,$0f2,0
        dc.w $0f4,0,$0f6,0
        dc.w $0f8,0,$0fa,0
        dc.w $0fc,0,$0fe,0
        incbin 'build/display-palette.copper'
        dc.w $106,0,$ffff,$fffe
