; Experimental native 320x200 RGB presentation through CyberGraphX API.
; Requires cybergraphics.library and a compatible 16-bit RTG mode.
VK_DRIVING_INPUT equ 1
        section code,code
start:
        movem.l d2-d7/a2-a6,-(sp)
        move.l $4.w,a6
        lea dosname,a1
        moveq #0,d0
        jsr -552(a6)
        move.l d0,dosbase
        beq .return
        move.l #1,rtg_status
        lea intuitionname,a1
        moveq #39,d0
        jsr -552(a6)
        move.l d0,intuitionbase
        beq .cleanup
        move.l #2,rtg_status
        lea cgxname,a1
        moveq #41,d0
        jsr -552(a6)
        move.l d0,cgxbase
        beq .cleanup
        lea graphicsname,a1
        moveq #0,d0
        jsr -552(a6)
        move.l d0,gfxbase
        beq .cleanup
        move.l #3,rtg_status
        move.l cgxbase,a6
        lea mode_tags,a0
        jsr -60(a6)
        cmp.l #-1,d0
        beq .cleanup
        move.l d0,screen_mode+4
        move.l #4,rtg_status
        move.l intuitionbase,a6
        suba.l a0,a0
        lea screen_tags,a1
        jsr -612(a6)
        move.l d0,rtg_screen
        beq .cleanup
        move.l #5,rtg_status
        bsr live_setup
        bsr preview_input_open
        clr.l frame_number
.loop:
        tst.b quit_state
        bne .quit
        bsr live_render
        lea chunky,a0
        lea rtg_rgb,a1
        lea rtg_palette,a2
        move.l #63999,d7
.convert:
        moveq #0,d0
        move.b (a0)+,d0
        move.l d0,d1
        add.l d0,d0
        add.l d1,d0
        lea (a2,d0.l),a3
        move.b (a3)+,(a1)+
        move.b (a3)+,(a1)+
        move.b (a3),(a1)+
        dbra d7,.convert
        move.l cgxbase,a6
        lea rtg_rgb,a0
        move.l rtg_screen,a1
        lea 84(a1),a1
        moveq #0,d0
        moveq #0,d1
        move.l #960,d2
        moveq #0,d3
        moveq #0,d4
        move.l #320,d5
        move.l #200,d6
        moveq #0,d7
        jsr -126(a6)
        move.l d0,rtg_pixels_written
        move.l gfxbase,a6
        jsr -270(a6)
        addq.l #1,frame_number
        bra .loop
.quit:
        bsr preview_input_close
        move.l dosbase,a6
        bsr live_write_trace
        lea rgb_name,a0
        lea rtg_rgb,a1
        move.l #192000,d3
        bsr write_file
        clr.l rtg_status
.cleanup:
        move.l rtg_screen,d0
        beq .libraries
        move.l d0,a0
        move.l intuitionbase,a6
        jsr -66(a6)
.libraries:
        move.l $4.w,a6
        move.l gfxbase,d0
        beq .cgx
        move.l d0,a1
        jsr -414(a6)
.cgx:
        move.l cgxbase,d0
        beq .intuition
        move.l d0,a1
        jsr -414(a6)
.intuition:
        move.l intuitionbase,d0
        beq .status
        move.l d0,a1
        jsr -414(a6)
.status:
        move.l dosbase,a6
        lea status_name,a0
        lea rtg_status,a1
        moveq #8,d3
        bsr write_file
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
.return:
        move.l rtg_status,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
write_file:
        movem.l d2-d7/a2-a6,-(sp)
        move.l a1,a2
        move.l d3,d6
        move.l a0,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .done
        move.l d0,d7
        move.l d0,d1
        move.l a2,d2
        move.l d6,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
        include 'preview_input.s'
        include 'live_race_adapter.s'
        include 'race_frame1x1.s'
        section state_data,data
mode_tags: dc.l $80050000,16,$80050001,320,$80050002,200,0,0
screen_tags:
        dc.l $80000023,320,$80000024,200,$80000025,16
screen_mode: dc.l $80000032,0
        dc.l $8000002d,15,$80000036,0,$80000038,1,0,0
frame_number: dc.l 0
dosbase: dc.l 0
intuitionbase: dc.l 0
cgxbase: dc.l 0
gfxbase: dc.l 0
rtg_screen: dc.l 0
rtg_status: dc.l 20
rtg_pixels_written: dc.l 0
dosname: dc.b 'dos.library',0
intuitionname: dc.b 'intuition.library',0
cgxname: dc.b 'cybergraphics.library',0
graphicsname: dc.b 'graphics.library',0
rgb_name: dc.b 'PROGDIR:live-rtg.rgb',0
status_name: dc.b 'PROGDIR:rtg-status.bin',0
        even
race_track_lut: incbin 'build/race-track-lut.bin'
hud_lut: incbin 'build/integration-hud-lut.bin'
cockpit_lut: incbin 'build/integration-cockpit-lut.bin'
rtg_palette: incbin 'build/integration-palette.rgb'
        include 'build/live_snapshot.i'
        section workspace,bss
chunky: ds.b 64000
rtg_rgb: ds.b 192000
