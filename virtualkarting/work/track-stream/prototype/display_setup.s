; Standalone display-requester prototype. Writes configuration only;
; does not launch or alter the preserved game binaries.
        section code,code
start:
        movem.l d2-d7/a2-a6,-(sp)
        moveq #20,d7
        move.l 4.w,a6
        suba.l a1,a1
        jsr -294(a6)
        move.l d0,a2
        tst.l 172(a2)
        bne .libraries
        lea 92(a2),a0
        jsr -384(a6)
        lea 92(a2),a0
        jsr -372(a6)
        move.l d0,wb_message
.libraries:
        lea dos_name,a1
        moveq #37,d0
        jsr -552(a6)
        move.l d0,dos_base
        beq .exit
        lea intuition_name,a1
        moveq #39,d0
        jsr -552(a6)
        move.l d0,intuition_base
        beq .cleanup
        move.l d0,a6
        suba.l a0,a0
        lea intro_request,a1
        suba.l a2,a2
        suba.l a3,a3
        jsr -588(a6)                  ; EasyRequestArgs
        moveq #0,d7
        tst.l d0
        beq .cleanup
        subq.l #1,d0                  ; 0 PAL, 1 NTSC, 2 RTG
        move.l d0,config_backend
        cmp.l #2,d0
        beq .rtg
        move.l #320,config_width
        move.l #200,config_height
        move.l #8,config_depth
        move.l #50,config_rate
        tst.l d0
        beq .save
        move.l #60,config_rate
        bra .save
.rtg:
        move.l 4.w,a6
        lea graphics_name,a1
        moveq #40,d0
        jsr -552(a6)
        move.l d0,graphics_base
        beq .error
        lea asl_name,a1
        moveq #38,d0
        jsr -552(a6)
        move.l d0,asl_base
        beq .error
        move.l d0,a6
        moveq #2,d0                   ; ASL_ScreenModeRequest
        lea mode_tags,a0
        jsr -48(a6)
        move.l d0,requester
        beq .error
        move.l d0,a0
        suba.l a1,a1
        jsr -60(a6)
        tst.l d0
        beq .cleanup
        move.l requester,a2
        move.l (a2),a1
        bsr filter_mode
        tst.l d0
        beq .error
        move.l (a2),config_mode
        ; Use the actual mode dimensions, not a virtual/scrolling screen.
        moveq #0,d0
        move.w mode_info+30,d0
        sub.w mode_info+26,d0
        addq.l #1,d0
        move.l d0,config_width
        moveq #0,d0
        move.w mode_info+32,d0
        sub.w mode_info+28,d0
        addq.l #1,d0
        move.l d0,config_height
        move.l #8,config_depth
        clr.l config_rate
.save:
        move.l dos_base,a6
        lea config_path,a0
        move.l a0,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .error
        move.l d0,d6
        move.l d0,d1
        lea config,a0
        move.l a0,d2
        moveq #32,d3
        jsr -48(a6)
        move.l d0,d5
        move.l d6,d1
        jsr -36(a6)
        tst.l d0
        beq .error
        cmp.l #32,d5
        bne .error
        move.l intuition_base,a6
        suba.l a0,a0
        lea saved_request,a1
        suba.l a2,a2
        suba.l a3,a3
        jsr -588(a6)
        bra .cleanup
.error:
        moveq #20,d7
        move.l intuition_base,d0
        beq .cleanup
        move.l d0,a6
        suba.l a0,a0
        lea error_request,a1
        suba.l a2,a2
        suba.l a3,a3
        jsr -588(a6)
.cleanup:
        move.l asl_base,d0
        beq .close_libs
        move.l d0,a6
        move.l requester,d0
        beq .close_libs
        move.l d0,a0
        jsr -54(a6)
.close_libs:
        move.l 4.w,a6
        lea libraries,a2
        moveq #3,d6
.close:
        move.l (a2)+,d0
        beq .next
        move.l d0,a1
        jsr -414(a6)
.next:
        dbra d6,.close
.exit:
        move.l wb_message,d0
        beq .return
        move.l 4.w,a6
        jsr -132(a6)
        move.l wb_message,a1
        jsr -378(a6)
.return:
        move.l d7,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts

; ASLSM_FilterFunc Hook: a1=DisplayID, a2=requester, preserve all
; nonvolatile registers. Do not trust FOREIGN alone on AROS UAE modes.
filter_mode:
        movem.l d2-d7/a2-a6,-(sp)
        move.l a1,d7
        move.l graphics_base,a6
        suba.l a0,a0
        lea mode_info,a1
        move.l #128,d0
        move.l #$80000000,d1
        move.l d7,d2
        jsr -756(a6)
        tst.l d0
        beq .reject
        tst.w mode_info+16
        bne .reject
        tst.l mode_info+18
        bmi .foreign
        move.l d7,d0
        and.l #$ff000000,d0
        cmp.l #$50000000,d0
        beq .foreign
        cmp.l #$10000000,d0
        bne .reject
.foreign:
        suba.l a0,a0
        lea mode_info,a1
        move.l #128,d0
        move.l #$80001000,d1
        move.l d7,d2
        jsr -756(a6)
        tst.l d0
        beq .reject
        cmp.w #8,mode_info+16
        blt .reject
        moveq #0,d0
        move.w mode_info+30,d0
        sub.w mode_info+26,d0
        cmp.l #319,d0
        blt .reject
        cmp.l #1919,d0
        bgt .reject
        moveq #0,d0
        move.w mode_info+32,d0
        sub.w mode_info+28,d0
        cmp.l #199,d0
        blt .reject
        cmp.l #1199,d0
        bgt .reject
        moveq #1,d0
        bra .done
.reject:
        moveq #0,d0
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
        dc.b 'VKDR'
        dc.l start,filter_mode,config,graphics_base,mode_info
        section setup_data,data
libraries:
asl_base: dc.l 0
graphics_base: dc.l 0
intuition_base: dc.l 0
dos_base: dc.l 0
requester: dc.l 0
wb_message: dc.l 0
config: dc.b 'VKDM'
        dc.l 1
config_backend: dc.l 0
config_mode: dc.l -1
config_width: dc.l 0
config_height: dc.l 0
config_depth: dc.l 8
config_rate: dc.l 50
filter_hook: dc.l 0,0,filter_mode,0,0
mode_tags:
        dc.l $80080001,title
        dc.l $80080064,$50001000
        dc.l $80080067,8
        dc.l $8008006d,0,$8008006e,0,$8008006f,0
        dc.l $80080070,0,$80080071,0
        dc.l $80080074,320,$80080075,1920
        dc.l $80080076,200,$80080077,1200
        dc.l $80080078,8,$80080079,8
        dc.l $8008007a,filter_hook
        dc.l 0,0
intro_request: dc.l 20,0,title,intro_text,intro_buttons
saved_request: dc.l 20,0,title,saved_text,ok_text
error_request: dc.l 20,0,title,error_text,ok_text
title: dc.b 'Virtual Karting - display setup prototype',0
intro_text: dc.b 'Select display output.',10,'This prototype saves a selection only.',0
intro_buttons: dc.b 'AGA PAL|AGA NTSC|RTG...|Cancel',0
saved_text: dc.b 'Selection saved to vk-display-test.bin.',10,'The milestone games are unchanged.',0
error_text: dc.b 'Unable to select or save this display mode.',0
ok_text: dc.b 'OK',0
config_path: dc.b 'PROGDIR:vk-display-test.bin',0
dos_name: dc.b 'dos.library',0
intuition_name: dc.b 'intuition.library',0
graphics_name: dc.b 'graphics.library',0
asl_name: dc.b 'asl.library',0
        even
        section setup_workspace,bss
mode_info: ds.b 128
