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
dosname: dc.b 'dos.library',0
inputname: dc.b 'PROGDIR:input.chunky',0
outputname: dc.b 'PROGDIR:output.planar',0
        even
        include 'normal/c2p1x1_8_c5_030.s'
        section bss,bss
chunky: ds.b 64032
planar: ds.b 64000
