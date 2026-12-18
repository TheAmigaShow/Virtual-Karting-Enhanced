        include 'engine.s'
        include 'live_clock.s'
        include 'live_sky.s'
        section code,code
        dc.b 'V2TK'
        dc.l live_setup,step,paint,engine,chunky,driving_keys,resolution_requested,config,reset_engine,tab_input_code,tab_state
live_setup:
        movem.l d0-d7/a0-a6,-(sp)
        lea engine,a0
        lea pristine,a1
        bsr save_state
        bsr load_mips
        bsr race_audio_reset
        move.b #2,live_sky_mode
        movem.l (sp)+,d0-d7/a0-a6
        rts
        include 'tracks.s'
        include 'filter.s'
        include 'menus.s'
        include 'fly.s'
        include 'records.s'
reset_engine:
        bra select_track
transfer:
        move.l #$50000/4-1,d0
        bsr .copy
        adda.l #$177000,a1
        move.l #$11000/4-1,d0
.copy:
        move.l (a0)+,(a1)+
        subq.l #1,d0
        bpl .copy
        rts
save_state:
        move.l #$50000/4-1,d0
        bsr .copy
        adda.l #$177000,a0
        move.l #$11000/4-1,d0
.copy:
.loop:
        move.l (a0)+,(a1)+
        subq.l #1,d0
        bpl .loop
        rts
live_render:
        movem.l d0-d7/a0-a6,-(sp)
        bsr joystick_update
        bsr live_clock_update
        bsr menu_update
        cmp.l #3,session_phase
        bne .sound
        tst.b restart_pending
        beq .ticks
        ; Join before restoring the original sample descriptor tables.
        cmp.l #5,music_owner
        bne .reset
        bsr sfx_end
        move.l #-1,music_owner
.reset:
        clr.b flyover_active
        bsr reset_engine
        bsr race_audio_reset
        tst.b fly_pending
        beq .loaded
        bsr fly_begin
.loaded:
        bsr live_clock_update   ; discard time spent unpacking the new course
        clr.l clock_accum
        move.l #1,live_due_ticks
.ticks:
        ; Establish SFX ownership before the first physics batch.
        cmp.l #5,music_owner
        beq .ready
        tst.b flyover_active
        bne .ready
        cmp.b #5,sound_choice
        bne .ready
        bsr session_sound_update
.ready:
        move.l live_due_ticks,d7
        beq .draw
        subq.l #1,d7
.tick:
        movem.l d7,-(sp)
        tst.b flyover_active
        beq .race
        bsr fly_step
        movem.l (sp)+,d7
        tst.b flyover_active
        beq .draw
        bra .advance
.race:
        bsr step
        movem.l (sp)+,d7
.advance:
        dbra d7,.tick
.draw:
        bsr paint
        tst.b engine+$7957
        beq .sound
        bsr show_results
.sound:
        bsr session_sound_update
        movem.l (sp)+,d0-d7/a0-a6
        rts
step:
        tst.b engine+$7957
        bne .done
        jsr engine+$c640
        bsr collect_lap
        move.l driving_keys,d0
        or.l joystick_keys,d0
        move.l d0,h21+$70b
        jsr engine+$f48c
        clr.b impact_this_tick
        clr.b hazard_this_tick
        jsr engine+$cae2
        move.b impact_this_tick,impact_held
        move.b hazard_this_tick,hazard_held
        jsr engine+$c0a8
        bsr pitch_tick
        bsr sfx_publish
.done:
        rts
paint:
        move.b resolution_requested,resolution_active
        tst.b flyover_active
        bne .objects
        jsr engine+$ceb6
        jsr engine+$111c8
        bsr get_pairs
        lea h22+$c30,a0
        lea heads,a1
        moveq #7,d7
.loop:
        move.l (a0)+,d0
        bne .have
        move.l #empty_sprite,d0
.have:
        move.l d0,(a1)+
        dbra d7,.loop
.objects:
        clr.l config+40
        jsr engine+$116ce
        ifd RTG_VARIABLE
        tst.l rtgv_surface
        beq .legacy
        tst.b rtgv_legacy_fast
        bne .legacy
        tst.b engine+$7957
        beq rtgv_render_scene
.legacy:
        endif
        lea config,a0
        bsr race_frame1x1
        bra filter_notice
capture_part:
        movem.l d0-d1/a0-a1,-(sp)
        move.l config+40,d0
        cmp.l #256,d0
        bhs .done
        ; Insert visible parts far to near. Keep equal depths in submission
        ; order so multi-part artwork stays intact. Only move 8-byte entries.
        move.l engine+$1179c,a0
        move.l -4(a0),d1
        lea depth_order,a0
        lea (a0,d0.l*8),a1
.scan:
        cmpa.l a0,a1
        beq.s .insert
        cmp.l -4(a1),d1
        ble.s .insert
        move.l -8(a1),(a1)
        move.l -4(a1),4(a1)
        subq.l #8,a1
        bra.s .scan
.insert:
        move.l d1,4(a1)
        move.l a1,a0
        mulu.w #84,d0
        lea parts,a1
        adda.l d0,a1
        move.l a1,(a0)
        lea engine+$15d1c,a0
        moveq #20,d1
.copy:
        move.l (a0)+,(a1)+
        dbra d1,.copy
        addq.l #1,config+40
.done:
        movem.l (sp)+,d0-d1/a0-a1
        rts
get_pairs:
        include 'pairs.s'
config:
        dc.l engine+$c1b0,h16,h7+$5000,0,chunky,race_track_lut
        dc.l heads,hud_lut,pairs,cockpit_lut,0,depth_order
session_phase: dc.l 3
flyover_active: dc.b 0
session_event: dc.b 0
restart_pending: dc.b 0
live_affine_mode: dc.b 0
        section vk2work,bss
custom_shadow: ds.b 4096
pristine: ds.b $61000
heads: ds.l 8
pairs: ds.b 60
empty_sprite: ds.b 16
parts: ds.b 84*256
depth_order: ds.b 8*256
live_affine_config: ds.l 20
session_key_held: ds.b 128
        section code,code
