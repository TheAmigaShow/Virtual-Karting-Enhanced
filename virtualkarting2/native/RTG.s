RTG_VARIABLE equ 1
VK2_FILTER equ 1
DIRECT_SKY equ 1


; Native 320x200 indexed RTG presentation through graphics.library v40.
; Requires an available foreign/RTG display mode at exactly 320x200.
VK_DRIVING_INPUT equ 1
        section code,code
start:
        include 'entry.s'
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
        lea graphicsname,a1
        moveq #40,d0
        jsr -552(a6)
        move.l d0,gfxbase
        beq .cleanup
        move.l #3,rtg_status
        move.l gfxbase,a6
        ifd RTG_VARIABLE
        bsr rtgv_request_mode
        else
        bsr choose_rtg_mode
        endif
        cmp.l #-1,d0
        beq .cleanup
        move.l d0,screen_mode+4
        ifd RTG_VARIABLE
        bsr rtgv_surface_open
        tst.l d0
        beq .cleanup
        cmp.l #320,rtgv_width
        bne .prepare_native_assets
        cmp.l #200,rtgv_height
        bne .prepare_native_assets
        st rtgv_legacy_fast
        bra .assets_ready
.prepare_native_assets:
        bsr rtgv_player_open
        tst.l d0
        beq .cleanup
        bsr rtgv_hud_open
        tst.l d0
        beq .cleanup
        pea rtgv_skymap
        pea rtgv_layout
        jsr rtg_sky_map
        addq.l #8,sp
.assets_ready:
        move.l rtgv_width,screen_tags+4
        move.l rtgv_height,screen_tags+12
        move.l rtgv_width,window_tags+20
        move.l rtgv_height,window_tags+28
        endif
        move.l #4,rtg_status
        move.l intuitionbase,a6
        suba.l a0,a0
        lea screen_tags,a1
        jsr -612(a6)
        move.l d0,rtg_screen
        beq .cleanup
        ; Private CUSTOMSCREEN: no SA_PubName, never published.
        ; A full-screen window owns the transparent pointer on this screen only.
        move.l d0,window_screen+4
        move.l #5,rtg_status
        suba.l a0,a0
        lea window_tags,a1
        jsr -606(a6)                 ; OpenWindowTagList
        move.l d0,rtg_window
        beq .cleanup
        move.l d0,a0
        lea blank_pointer,a1
        moveq #1,d0
        moveq #16,d1
        moveq #0,d2
        moveq #0,d3
        jsr -270(a6)                 ; SetPointer (Intuition)
        move.l rtg_screen,a0
        jsr -252(a6)                 ; ScreenToFront
        move.l gfxbase,a6
        move.l rtg_screen,a0
        lea 44(a0),a0
        lea rtg_palette32,a1
        jsr -882(a6)
        bsr live_setup
        move.l dosbase,a6
        bsr settings_init
        bsr settings_load
        ifd NATIVE_SESSION
        move.l dosbase,a6
        bsr session_records_load
        ifd PERSIST_SETTINGS
        bsr settings_load
        endif
        move.l gfxbase,a6
        endif
        bsr menu_start
        bsr session_sound_open
        bsr live_clock_open
        ifd NATIVE_SESSION
        bsr session_sound_open
        endif
        bsr preview_input_open
        tst.b input_added
        bne .input_ok
        st quit_state
.input_ok:
        clr.l frame_number
.loop:
        tst.b quit_state
        bne .quit
        ifd PERF_PROFILE
        bsr profile_begin
        endif
        bsr live_render
        ifd PERF_PROFILE
        moveq #0,d0
        bsr profile_mark
        endif
        ifd VK2_FILTER
        ifnd RTG_VARIABLE
        tst.b session_palette_dirty
        beq .palette_ready
        move.l gfxbase,a6
        move.l rtg_screen,a0
        lea 44(a0),a0
        move.l session_palette_ptr,a1
        jsr -882(a6)
        clr.b session_palette_dirty
.palette_ready:
        endif
        endif
        ifd PERF_PROFILE
        moveq #1,d0
        bsr profile_mark
        endif
        ifd RTG_VARIABLE
        bsr rtgv_present_frame
        bsr rtgv_transition_begin
        endif
        move.l gfxbase,a6
        move.l rtg_screen,a0
        lea 84(a0),a0
        ifd RTG_VARIABLE
        move.l rtgv_framebuffer,a2
        move.l rtgv_width,d2
        subq.l #1,d2
        move.l rtgv_height,d3
        subq.l #1,d3
        move.l rtgv_layout+8,d4
        else
        lea chunky,a2
        endif
        moveq #0,d0
        moveq #0,d1
        ifnd RTG_VARIABLE
        move.l #319,d2
        move.l #199,d3
        move.l #320,d4
        endif
        jsr -1056(a6)
        ifd RTG_VARIABLE
        bsr rtgv_transition_finish
        endif
        ifd PERF_PROFILE
        moveq #0,d0
        bsr profile_display_mark
        bsr profile_display_no_overlay
        endif
        ifd RTG_VARIABLE
        move.l rtgv_width,d0
        mulu.l rtgv_height,d0
        move.l d0,rtg_pixels_written
        else
        move.l #64000,rtg_pixels_written
        endif
        ifd PERF_PROFILE
        moveq #2,d0
        bsr profile_mark
        endif

        move.l gfxbase,a6
        jsr -270(a6)
        ifd PERF_PROFILE
        moveq #3,d0
        bsr profile_mark
        endif
        addq.l #1,frame_number
        bra .loop
.quit:
        bsr preview_input_close
        ifnd SCENE_PROFILE
        bsr session_sound_close
        bsr live_clock_close
        endif
        ifd NATIVE_SESSION
        bsr session_sound_close
        endif
        ifd SCENE_PROFILE
        bsr scene_division_benchmark
        bsr session_sound_close
        bsr live_clock_close
        endif
        move.l dosbase,a6
        bsr collect_lap
        bsr settings_save
        clr.l rtg_status
.cleanup:
        move.l rtg_window,d0
        beq .close_screen
        move.l intuitionbase,a6
        move.l d0,a0
        jsr -60(a6)                  ; ClearPointer
        move.l rtg_window,a0
        jsr -72(a6)                  ; CloseWindow before CloseScreen
        clr.l rtg_window
.close_screen:
        move.l rtg_screen,d0
        beq .libraries
        move.l d0,a0
        move.l intuitionbase,a6
        jsr -66(a6)
.libraries:
        ifd RTG_VARIABLE
        bsr rtgv_hud_close
        bsr rtgv_player_close
        bsr rtgv_surface_close
        endif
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
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
.return:
        move.l rtg_status,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
choose_rtg_mode:
        movem.l d2-d7/a2-a6,-(sp)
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
        move.w rtg_modeinfo+30,d0
        sub.w rtg_modeinfo+26,d0
        cmp.w #319,d0
        bne .next
        move.w rtg_modeinfo+32,d0
        sub.w rtg_modeinfo+28,d0
        cmp.w #199,d0
        bne .next
.done:
        move.l d7,d0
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
        ifd RTG_VARIABLE
        include 'rtg_mode_request.s'
        include 'rtg_surface.s'
        include 'rtg_player_assets.s'
        include 'rtg_hud_assets.s'
        include 'rtg_scene_bridge.s'
        include 'rtg_transition.s'
        include '../virtualkarting/work/filter-extra/layout.i'
        include '../virtualkarting/work/filter-extra/edges.i'
        include 'rtg_mips.s' 
        include 'rtg_muldiv.s'
        include 'rtg_fast320.s'
        section code,code
rtgv_prepare_bitmap_frame:
        movem.l d2-d7/a2-a6,-(sp)
        pea chunky
        pea rtgv_bitmap_palette
        move.l session_palette_ptr,-(sp)
        jsr rtg_art_palette
        lea 12(sp),sp
        move.l d0,-(sp)
        pea rtgv_ymap
        pea rtgv_xmap
        pea chunky
        move.l rtgv_surface,-(sp)
        pea rtgv_layout
        jsr rtg_art_prepare_palette
        lea 24(sp),sp
        move.l #rtgv_bitmap_palette,rtgv_pending_palette
        movem.l (sp)+,d2-d7/a2-a6
        rts
        endif
        include 'input.s' 
        include 'bridge.s'
        include 'race_frame1x1.s'
        section state_data,data
mode_tags: dc.l $80050000,16,$80050001,320,$80050002,200,0,0
screen_tags:
        dc.l $80000023,320,$80000024,200,$80000025,8
screen_mode: dc.l $80000032,0
        dc.l $8000002d,15,$80000036,0,$80000038,1
        ; SA_Draggable=false, SA_Exclusive=true, SA_AutoScroll=false.
        dc.l $8000003e,0,$8000003f,1,$80000039,0,0,0
window_tags:
        dc.l $80000064,0,$80000065,0,$80000066,320,$80000067,200
window_screen: dc.l $80000070,0       ; WA_CustomScreen
        ; Borderless, backdrop, active, RMBTrap, simple/no-care refresh.
        dc.l $8000006b,$00031940,$8000006a,0,0,0
frame_number: dc.l 0
dosbase: dc.l 0
intuitionbase: dc.l 0
cgxbase: dc.l 0
gfxbase: dc.l 0
rtg_screen: dc.l 0
rtg_window: dc.l 0
rtg_status: dc.l 20
rtg_pixels_written: dc.l 0
dosname: dc.b 'dos.library',0
intuitionname: dc.b 'intuition.library',0
cgxname: dc.b 'cybergraphics.library',0
graphicsname: dc.b 'graphics.library',0
rgb_name: dc.b 'PROGDIR:live-rtg.chunky',0
modes_name: dc.b 'PROGDIR:rtg-modes.bin',0
status_name: dc.b 'PROGDIR:rtg-status.bin',0
        even
race_track_lut: incbin '../virtualkarting/build/race-track-lut.bin'
hud_lut: incbin '../virtualkarting/build/integration-hud-lut.bin'
cockpit_lut: incbin '../virtualkarting/build/integration-cockpit-lut.bin'
rtg_palette: incbin '../virtualkarting/build/integration-palette.rgb'

        ifd GROUND_FAST
        section workspace,bss,fast
        else
        section workspace,bss
        endif
chunky: ds.b 64000


rtg_modeinfo: ds.b 128
        section rtg_colors,data
rtg_palette32: incbin '../virtualkarting/build/rtg-palette32.bin'

        section rtg_modes,bss

        section pointer_data,data_c
        ; Standard 16-pixel sprite: control words, one transparent row, terminator.
blank_pointer: dcb.w 6,0

        include 'sound.s'
