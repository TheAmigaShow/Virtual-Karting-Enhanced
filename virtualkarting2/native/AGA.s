VK2_FILTER equ 1
DIRECT_SKY equ 1
RACE_REPLAY equ 1
LIVE_RACE equ 1
VK_DRIVING_INPUT equ 1
; Native AGA display-loop integration test, NOT a playable game replacement.
; Fixed resampled scene, captured HUD, 144 original-controller cockpit states.
        ifd RACE_REPLAY

        ifd LIVE_RACE
FRAME_COUNT equ 2147483647
        else
FRAME_COUNT equ RACE_COUNT
        endif
        else
FRAME_COUNT equ 144
        endif
BPLX equ 320
BPLY equ 200
BPLSIZE equ 8000
        section code,code
start:
        include 'entry.s'
        movem.l d2-d7/a2-a6,-(sp)
        move.l 4.w,a6
        lea dosname(pc),a1
        moveq #0,d0
        jsr -552(a6)
        tst.l d0
        beq .fail
        move.l d0,a6
        bsr relocate_assets
        bsr settings_init
        bsr settings_load
        ifd NATIVE_SESSION
        bsr session_records_load
        ifd PERSIST_SETTINGS
        bsr settings_load
        endif
        endif
        ifd LIVE_RACE
        bsr menu_start
        bsr session_sound_open
        bsr live_clock_open
        ifd NATIVE_SESSION
        bsr session_sound_open
        endif
        endif
        move.l #320,d0
        move.l #200,d1
        moveq #0,d3
        jsr c2p1x1_8_c5_030_init
        ifd GROUND_FAST
        bsr c2p_aligned_prepare
        endif
        clr.l frame_number
        bsr render_frame
        lea chunky,a0
        lea planar0,a1
        bsr resolution_c2p
        bsr display_test
        ifd LIVE_RACE
        ifd NATIVE_SESSION
        bsr session_sound_close
        endif
        ifd SCENE_PROFILE
        bsr scene_division_benchmark
        endif

        bsr session_sound_close
        bsr live_clock_close
        bsr collect_lap
        bsr settings_save
        endif
.close:
        move.l a6,a1
        move.l 4.w,a6
        jsr -414(a6)
        moveq #0,d0
        bra .return
.fail:
        moveq #20,d0
.return:
        movem.l (sp)+,d2-d7/a2-a6
        rts
relocate_assets:
        ifd RACE_REPLAY
        ifd LIVE_RACE
        bra live_setup
        else
        bra race_relocate
        endif
        else
        lea assets,a0
        move.l a0,d0
        lea hud_heads,a1
        moveq #7,d1
.hud:
        add.l d0,(a1)+
        dbra d1,.hud
        lea frames,a1
        move.w #431,d1
.cockpit:
        add.l d0,(a1)+
        add.l d0,(a1)+
        lea 12(a1),a1
        dbra d1,.cockpit
        rts
        endif
render_frame:
        ifd RACE_REPLAY
        ifd LIVE_RACE
        bra live_render
        else
        bra race_render
        endif
        else
        movem.l d2-d7/a2-a6,-(sp)
        lea background,a0
        lea chunky,a1
        move.w #15999,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        lea hud_heads,a0
        lea chunky,a1
        lea hud_lut,a2
        bsr hud_composite
        move.l frame_number(pc),d0
        mulu.l #60,d0
        lea frames,a3
        adda.l d0,a3
        moveq #2,d7
.pair:
        move.l a3,a0
        lea chunky,a1
        lea cockpit_lut,a2
        bsr cockpit_composite
        lea 20(a3),a3
        dbra d7,.pair
        movem.l (sp)+,d2-d7/a2-a6
        rts
        endif
set_planes:
        movem.l d0/d7/a0-a2,-(sp)
        move.l front_buffer(pc),a0
        lea copper_planes+2,a1
        lea $dff0e0,a2
        moveq #7,d7
.loop:
        move.l a0,d0
        ; WaitTOF may return after the Copper has fetched this frame's pointers.
        ; Set the hardware pointers during VBlank as well as next frame's list,
        ; so the buffer released for rendering really is no longer displayed.
        move.l d0,(a2)+
        move.w d0,4(a1)
        swap d0
        move.w d0,(a1)
        adda.l #8000,a0
        addq.l #8,a1
        dbra d7,.loop
        movem.l (sp)+,d0/d7/a0-a2
        rts
frame_number: dc.l 0
front_buffer: dc.l planar0
back_buffer: dc.l planar1
display_test:
        movem.l d2-d7/a2-a6,-(sp)
        bsr session_apply_aga_palette
        bsr preview_input_open
        tst.b input_added
        bne .input_ok
        st quit_state
.input_ok:
        move.l $4.w,a6
        lea graphicsname(pc),a1
        moveq #0,d0
        jsr -552(a6)
        tst.l d0
        beq .done
        move.l d0,a6
        move.l 34(a6),a5
        move.l 38(a6),saved_copinit
        clr.w saved_beamcon
        btst #2,207(a6)
        beq .saved_mode
        move.w #$20,saved_beamcon
.saved_mode:
        move.w #$20,copper_beamcon+2
        sub.l a1,a1
        jsr -222(a6)
        jsr -270(a6)
        jsr -270(a6)
        move.l front_buffer(pc),a0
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
        clr.l frame_number
.frames:
        tst.b quit_state
        bne .restore
        ifd PERF_PROFILE
        bsr profile_begin
        endif
        bsr render_frame
        ifd PERF_PROFILE
        moveq #0,d0
        bsr profile_mark
        endif
        ifd NATIVE_SESSION
        bsr session_apply_aga_palette
        bsr session_sound_update
        endif
        ifd PERF_PROFILE
        moveq #1,d0
        bsr profile_mark
        endif
        lea chunky,a0
        move.l back_buffer(pc),a1
        bsr resolution_c2p
        ifd PERF_PROFILE
        moveq #2,d0
        bsr profile_mark
        endif
        jsr -270(a6)
        move.l front_buffer(pc),d0
        move.l back_buffer(pc),front_buffer
        move.l d0,back_buffer
        bsr session_apply_aga_palette
        bsr set_planes
        ifd PERF_PROFILE
        moveq #3,d0
        bsr profile_mark
        endif
display_toggle_begin equ *
        tst.b tab_state
        beq .no_toggle
        clr.b tab_state
        eor.w #$20,copper_beamcon+2
.no_toggle:
display_toggle_end equ *
        ifd LIVE_RACE
        bra .advance
        endif
                ifd RACE_REPLAY
        ifd OBJECT_FIXTURE
        moveq #99,d5
        else
        ifd LIVE_RACE
        moveq #0,d5
        else
        moveq #14,d5
        endif
        endif
        else
        moveq #3,d5
        endif
.hold:
        tst.b quit_state
        bne .restore
        jsr -270(a6)
        dbra d5,.hold
.advance:
        addq.l #1,frame_number
        cmp.l #FRAME_COUNT,frame_number
        blt .frames
.restore:
        move.w #$7fff,$96(a4)
        move.l saved_copinit(pc),$80(a4)
        move.w #0,$88(a4)
        move.w saved_beamcon(pc),$1dc(a4)
        move.l a5,a1
        jsr -222(a6)
        jsr -270(a6)
        jsr -270(a6)
        and.w #$07ff,d6
        or.w #$8000,d6
        move.w d6,$96(a4)
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
.done:
        bsr preview_input_close
        movem.l (sp)+,d2-d7/a2-a6
        rts
saved_copinit: dc.l 0
saved_beamcon: dc.w 0
        include 'input.s'
graphicsname: dc.b 'graphics.library',0
dosname: dc.b 'dos.library',0
        ifd RACE_REPLAY
outputname: dc.b 'PROGDIR:race-replay.planar',0
        else
outputname: dc.b 'PROGDIR:integration.planar',0
        endif
        even
        include 'normal/c2p1x1_8_c5_030.s'
        ifd RACE_REPLAY
        ifd LIVE_RACE
        include 'bridge.s'
        else
        include 'race_replay_adapter.s'
        endif
        include 'aga_frame.s'
        section state_data,data
        ifd LIVE_RACE

        else
race_records: incbin '../virtualkarting/build/race-records.bin'
race_object_images: incbin '../virtualkarting/build/race-object-images.bin'
        even
race_texture: incbin '../virtualkarting/build/race-texture.bin'
race_trig: incbin '../virtualkarting/build/race-trig.bin'
        endif
        section state_data,data
race_track_lut: incbin '../virtualkarting/build/race-track-lut.bin'
hud_lut: incbin '../virtualkarting/build/integration-hud-lut.bin'
cockpit_lut: incbin '../virtualkarting/build/integration-cockpit-lut.bin'
race_config: dcb.l 12,0
        else
        include 'hud_composite.s'
        section state_data,data
background: incbin '../virtualkarting/build/integration-background.bin'
hud_heads: incbin '../virtualkarting/build/integration-heads.bin'
hud_lut: incbin '../virtualkarting/build/integration-hud-lut.bin'
cockpit_lut: incbin '../virtualkarting/build/integration-cockpit-lut.bin'
frames: incbin '../virtualkarting/build/integration-frames.bin'
assets: incbin '../virtualkarting/build/integration-assets.bin'
        endif
        section workspace,bss
chunky: ds.b 64032
        section chip,bss_c
planar0: ds.b 64000
planar1: ds.b 64000
        section copper_data,data_c
copper:
copper_beamcon:
        dc.w $1dc,$0020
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
copper_palette:
        incbin '../virtualkarting/build/integration-palette.copper'
        dc.w $106,0,$ffff,$fffe

        ifd VK2_FILTER
        section code,code
session_apply_aga_palette:
        tst.b session_palette_dirty
        beq .done
        movem.l d0/a0-a1,-(sp)
        move.l session_palette_ptr,a0
        lea copper_palette,a1
        move.w #527,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        clr.b session_palette_dirty
        movem.l (sp)+,d0/a0-a1
.done:
        rts
        endif

        section code,code
        include 'aga_display.s'
        ifd NATIVE_PRESENTATION
        section code,code
        dc.b 'VKTV'
        dc.l display_toggle_begin,display_toggle_end,copper_beamcon+2,tab_state
        endif

        include 'sound.s'
