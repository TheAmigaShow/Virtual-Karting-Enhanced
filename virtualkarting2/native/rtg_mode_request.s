; RTG-only startup requester. Returns mode ID or -1; dimensions feed layout.
; Must run before input, audio or private screen ownership.
        section code,code
rtgv_request_mode:
        ifd RTGV_NATIVE_TEST
        ; Isolated AROS test executable only: exercise screen/rendering without
        ; ASL, which is absent in the minimal local ROM. Never a release default.
        bra rtgv_native_test_mode
        endif
        movem.l d2-d7/a2-a6,-(sp)
        move.l #1,rtgv_request_status
        moveq #-1,d7
        move.l 4.w,a6
        lea rtgv_p96name,a1
        moveq #2,d0
        jsr -552(a6)
        move.l d0,rtgv_p96base
        lea cgxname,a1
        moveq #40,d0
        jsr -552(a6)
        move.l d0,cgxbase
        lea rtgv_aslname,a1
        moveq #38,d0
        jsr -552(a6)
        move.l d0,a5
        tst.l d0
        bne .asl
        ; Minimal AROS ROM without ASL retains the private 320x200 mode.
        move.l gfxbase,a6
        bsr choose_rtg_mode
        move.l d0,d7
        move.l #320,rtgv_width
        move.l #200,rtgv_height
        bra .return
.asl:
        move.l #2,rtgv_request_status
        move.l a5,a6
        moveq #2,d0
        lea rtgv_mode_tags,a0
        jsr -48(a6)
        move.l d0,a4
        tst.l d0
        beq .close
        clr.l rtgv_aros_req
        cmp.l #$0032000b,20(a5)
        bne .normal_asl
        move.l a4,rtgv_aros_req
.normal_asl:
        move.l #3,rtgv_request_status
        move.l a4,a0
        suba.l a1,a1
        jsr -60(a6)
        tst.l d0
        beq .free
        move.l #4,rtgv_request_status
        move.l (a4),a1
        bsr rtgv_filter_mode
        tst.l d0
        beq .free
        moveq #0,d0
        move.w rtg_modeinfo+30,d0
        sub.w rtg_modeinfo+26,d0
        addq.l #1,d0
        move.l d0,rtgv_width
        moveq #0,d0
        move.w rtg_modeinfo+32,d0
        sub.w rtg_modeinfo+28,d0
        addq.l #1,d0
        move.l d0,rtgv_height
        move.l #5,rtgv_request_status
        move.l (a4),d7
.free:
        move.l a5,a6
        move.l a4,a0
        jsr -54(a6)
.close:
        move.l a5,a1
        move.l 4.w,a6
        jsr -414(a6)
.done:
        ; A cancelled requester is silent. Missing ASL/allocation failure gets
        ; an actionable message while Intuition is still open.
        cmp.l #-1,d7
        bne .return
        cmp.l #2,rtgv_request_status
        bhi .return
        lea rtgv_asl_error,a0
        cmp.l #1,rtgv_request_status
        beq .error_text
        lea rtgv_alloc_error,a0
.error_text:
        move.l a0,rtgv_error_easy+12
        move.l intuitionbase,a6
        suba.l a0,a0
        lea rtgv_error_easy,a1
        suba.l a2,a2
        suba.l a3,a3
        jsr -588(a6)
.return:
        move.l 4.w,a6
        move.l rtgv_p96base,d0
        beq .no_p96
        clr.l rtgv_p96base
        move.l d0,a1
        jsr -414(a6)
.no_p96:
        move.l cgxbase,d0
        beq .no_cgx
        clr.l cgxbase
        move.l d0,a1
        jsr -414(a6)
.no_cgx:
        move.l d7,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgv_asl_filter:
        tst.l rtgv_aros_req
        beq rtgv_filter_mode
        cmpa.l rtgv_aros_req,a1
        bne rtgv_filter_mode
        move.l d3,a1
rtgv_filter_mode:
        movem.l d2-d7/a2-a6,-(sp)
        move.l a1,d7
        move.l gfxbase,a6
        suba.l a0,a0
        lea rtg_modeinfo,a1
        move.l #128,d0
        move.l #$80000000,d1
        move.l d7,d2
        jsr -756(a6)
        tst.l d0
        beq .reject
        tst.w rtg_modeinfo+16
        bne .reject
        tst.l rtg_modeinfo+18
        bmi .foreign
        move.l d7,d0
        and.l #$ff000000,d0
        cmp.l #$50000000,d0
        beq .foreign
        cmp.l #$10000000,d0
        beq .foreign
        move.l rtgv_p96base,d0
        beq .try_cgx
        move.l d0,a6
        move.l d7,d0
        moveq #6,d1                  ; P96IDA_ISP96
        jsr -84(a6)                  ; p96GetModeIDAttr
        tst.l d0
        bne .foreign
.try_cgx:
        move.l cgxbase,d0
        beq .reject
        move.l d0,a6
        move.l d7,d0
        jsr -54(a6)                  ; IsCyberModeID
        tst.l d0
        beq .reject
.foreign:
        move.l gfxbase,a6
        suba.l a0,a0
        lea rtg_modeinfo,a1
        move.l #128,d0
        move.l #$80001000,d1
        move.l d7,d2
        jsr -756(a6)
        tst.l d0
        beq .reject
        cmp.w #8,rtg_modeinfo+16
        bne .reject
        moveq #0,d0
        move.w rtg_modeinfo+30,d0
        sub.w rtg_modeinfo+26,d0
        cmp.l #319,d0
        blt .reject
        cmp.l #1919,d0
        bgt .reject
        moveq #0,d0
        move.w rtg_modeinfo+32,d0
        sub.w rtg_modeinfo+28,d0
        cmp.l #199,d0
        bne .normal_height
        move.w rtg_modeinfo+30,d1
        sub.w rtg_modeinfo+26,d1
        cmp.w #319,d1
        beq .height_ok
.normal_height:
        cmp.l #239,d0
        blt .reject
.height_ok:
        cmp.l #1199,d0
        bgt .reject
        moveq #1,d0
        bra .done
.reject:
        moveq #0,d0
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts

        section rtgv_mode_data,data
rtgv_p96name: dc.b 'Picasso96API.library',0
        even
rtgv_p96base: dc.l 0
rtgv_aros_req: dc.l 0
rtgv_request_status: dc.l 0
rtgv_width: dc.l 0
rtgv_height: dc.l 0
rtgv_hook: dc.l 0,0,rtgv_asl_filter,0,0
rtgv_error_easy: dc.l 20,0,rtgv_title,rtgv_asl_error,rtgv_ok
rtgv_mode_tags:
        dc.l $80080001,rtgv_title
        dc.l $80080067,8
        dc.l $8008006d,0,$8008006e,0,$8008006f,0
        dc.l $80080070,0,$80080071,0
        dc.l $80080074,320,$80080075,1920
        dc.l $80080076,200,$80080077,1200
        dc.l $80080078,8,$80080079,8
        dc.l $8008007a,rtgv_hook
        dc.l 0,0
rtgv_ok: dc.b 'OK',0
rtgv_asl_error: dc.b 'RTG mode selection needs asl.library version 38 or newer.',10,'Install it in LIBS: and try again.',0
rtgv_alloc_error: dc.b 'Could not allocate the screen mode requester.',10,'Free some memory and try again.',0
rtgv_request_status_name: dc.b 'PROGDIR:rtg-request.bin',0
rtgv_aslname: dc.b 'asl.library',0
rtgv_title: dc.b 'Virtual Karting II Enhanced - RTG display',0
        even

        ifd RTGV_NATIVE_TEST
        section code,code
        ifnd RTGV_TEST_WIDTH
RTGV_TEST_WIDTH equ 640
RTGV_TEST_HEIGHT equ 480
        endif
rtgv_native_test_mode:
        movem.l d2-d7/a2-a6,-(sp)
        move.l gfxbase,a6
        moveq #-1,d7
.next:
        move.l d7,d0
        jsr -732(a6)
        move.l d0,d7
        cmp.l #-1,d7
        beq .done
        move.l d7,a1
        bsr rtgv_filter_mode
        tst.l d0
        beq .next
        moveq #0,d0
        move.w rtg_modeinfo+30,d0
        sub.w rtg_modeinfo+26,d0
        cmp.w #RTGV_TEST_WIDTH-1,d0
        bne .next
        moveq #0,d0
        move.w rtg_modeinfo+32,d0
        sub.w rtg_modeinfo+28,d0
        cmp.w #RTGV_TEST_HEIGHT-1,d0
        bne .next
        move.l #RTGV_TEST_WIDTH,rtgv_width
        move.l #RTGV_TEST_HEIGHT,rtgv_height
.done:
        move.l d7,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
        endif
