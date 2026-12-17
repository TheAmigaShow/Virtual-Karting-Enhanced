; Native AmigaDOS/AROS executable: read 320x200 chunky file, convert with
; Kalms' 68030 routine, write planar result for independent host comparison.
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
        move.l a6,-(sp)
        move.l $4.w,a6
        lea intuitionname(pc),a1
        moveq #0,d0
        jsr -552(a6)
        tst.l d0
        beq display_return
        move.l d0,a4
        move.l a4,a6
        lea newscreen(pc),a0
        jsr -198(a6)
        tst.l d0
        beq close_intuition
        move.l d0,a5
        move.l $4.w,a6
        lea graphicsname(pc),a1
        moveq #39,d0
        jsr -552(a6)
        tst.l d0
        beq close_screen
        move.l d0,a6
        lea 44(a5),a0
        lea rgb32(pc),a1
        jsr -882(a6)
        ; OpenScreen may clear its custom bitmap; draw after opening it.
        lea chunky,a0
        lea planar,a1
        jsr c2p1x1_8_c5_030
        lea bitmap(pc),a0
        move.l 88(a5),a1
        moveq #0,d0
        moveq #0,d1
        moveq #0,d2
        moveq #0,d3
        move.l #320,d4
        move.l #200,d5
        move.l #$c0,d6
        move.l #$ff,d7
        sub.l a2,a2
        jsr -30(a6)
        jsr -228(a6)
        move.w #5999,d7
.show_frame:
        jsr -270(a6)
        dbra d7,.show_frame
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
close_screen:
        move.l a4,a6
        move.l a5,a0
        jsr -66(a6)
close_intuition:
        move.l a4,a1
        move.l $4.w,a6
        jsr -414(a6)
display_return:
        move.l (sp)+,a6
        rts
intuitionname: dc.b 'intuition.library',0
graphicsname: dc.b 'graphics.library',0
screen_title: dc.b 'Virtual Karting - Kalms C2P AGA test',0
        even
newscreen:
        dc.w 0,0,320,200,8
        dc.b 0,1
        dc.w 0,$4f
        dc.l 0,screen_title,0,bitmap
bitmap:
        dc.w 40,200
        dc.b 0,8
        dc.w 0
        dc.l planar,planar+8000,planar+16000,planar+24000
        dc.l planar+32000,planar+40000,planar+48000,planar+56000
rgb32:
        incbin 'build/palette.rgb32'
dosname: dc.b 'dos.library',0
inputname: dc.b 'PROGDIR:input.chunky',0
outputname: dc.b 'PROGDIR:output.planar',0
        even
        include 'normal/c2p1x1_8_c5_030.s'
        section bss,bss
chunky: ds.b 64032
        section chip,bss_c
planar: ds.b 64000
