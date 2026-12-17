; Native VK2 screen flow. Only the main task loads circuits or changes palette.
        section code,code
        dc.b 'V2UI'
        dc.l menu_start,menu_update,session_phase,main_choice,kart_class,track_choice
        dc.l qualifying,session_palette_id,session_palette_ptr,show_results,grid_data
        dc.l session_event,live_due_ticks,live_render,menu_option,session_palette_dirty
menu_start:
        move.l #6,session_phase
        move.l #75,intro_ticks
        rts
; a0 grid/time pair, d1 h17 local class/track offset
grid_address:
        move.l engine+$7948,d1
        tst.l kart_class
        bne .class
        addq.l #3,d1
.class:
        move.l d1,d0
        lsl.l #2,d1
        cmp.b #3,current_track
        blo .disk
        addq.l #6,d0
.disk:
        lea grid_data,a0
        lea (a0,d0.l*8),a0
        rts
menu_update:
        moveq #0,d6
        move.b session_event,d6
        clr.b session_event
        tst.b restart_pending
        beq .normal
        cmp.l #3,session_phase
        beq .preserve
        cmp.l #4,session_phase
        beq .preserve
        clr.b qualifying
.preserve:
        moveq #0,d0
        move.b requested_track,d0
        move.l d0,track_choice
        bra .go
.normal:
        cmp.b #$41,d6
        beq .main
        cmp.b #$37,d6
        beq .main
        cmp.l #3,session_phase
        beq .drive
        cmp.l #4,session_phase
        beq .results
        cmp.l #6,session_phase
        bhs .intro
        cmp.l #5,session_phase
        beq .options
        cmp.l #2,session_phase
        beq .tracks
        cmp.l #1,session_phase
        beq .kart
        lea main_choice,a2
        moveq #4,d2
        bsr menu_arrows
        cmp.b #$44,d6
        bne .draw
        move.l main_choice,d0
        cmp.l #2,d0
        beq .open_kart
        cmp.l #3,d0
        beq .open_options
        cmp.l #4,d0
        beq .open_tracks
        tst.l d0
        seq qualifying
        st fly_pending
        move.b track_choice+3,requested_track
        st restart_pending
.go:
        move.l #3,session_phase
        moveq #7,d0
        bsr select_palette
        clr.l driving_keys
        rts
.drive:
        tst.b flyover_active
        beq .playing
        cmp.b #$44,d6
        bne .return
        clr.b flyover_active
        st restart_pending
        rts
.playing:
        tst.b qualifying
        beq .return
        cmp.b #$44,d6
        bne .return
        move.l #3,engine+$7950
        st engine+$7957
.return:
        rts
.results:
        cmp.b #$44,d6
        bne .return
        bra .main
.intro:
        cmp.b #$44,d6
        beq .main
        move.l live_due_ticks,d0
        sub.l d0,intro_ticks
        bgt .draw
        cmp.l #7,session_phase
        beq .main
        move.l #7,session_phase
        move.l #110,intro_ticks
        bra .draw
.open_kart:
        move.l #1,session_phase
        bra .draw
.open_tracks:
        move.l #2,session_phase
        bra .draw
.open_options:
        move.l #5,session_phase
        clr.l menu_option
        bra .draw
.kart:
        lea kart_class,a2
        moveq #1,d2
        bra .arrows
.tracks:
        lea track_choice,a2
        moveq #5,d2
.arrows:
        bsr menu_arrows
        cmp.b #$44,d6
        bne .draw
.main:
        clr.b flyover_active
        clr.b fly_pending
        clr.l session_phase
        move.l #1,main_choice
        clr.l driving_keys
        bra .draw
.options:
        cmp.b #$4c,d6
        beq .row
        cmp.b #$4d,d6
        beq .row
        cmp.b #$44,d6
        beq .change
        cmp.b #$4e,d6
        beq .change
        cmp.b #$4f,d6
        bne .draw
.change:
        move.l menu_option,d0
        beq .pixels
        cmp.l #1,d0
        beq .filter
        cmp.l #2,d0
        beq .audio
        cmp.b #$44,d6
        bne .draw
        cmp.l #3,d0
        beq .main
        st quit_state
        rts
.pixels:
        eor.b #1,resolution_requested
        bra .draw
.filter:
        addq.b #1,mip_enabled
        cmp.b #3,mip_enabled
        blo .draw
        clr.b mip_enabled
        bra .draw
.audio:
        addq.b #1,sound_choice
        cmp.b #7,sound_choice
        blo .draw
        clr.b sound_choice
        bra .draw
.row:
        lea menu_option,a2
        moveq #4,d2
        bsr menu_arrows
.draw:
        move.l session_phase,d0
        lea phase_art,a0
        move.b (a0,d0.l),d0
        cmp.l #5,d0
        bne .chosen
        cmp.l #3,track_choice
        blo .chosen
        addq.l #1,d0
.chosen:
        cmp.l session_palette_id,d0
        bne .redraw
        tst.b d6
        bne .redraw
        cmp.l #5,session_phase
        bne .return
.redraw:
        bsr select_palette
        lea menu_images,a0
        move.l (a0,d0.l*4),a0
        lea chunky,a1
        move.w #1999,d1
.copy:
        rept 8
        move.l (a0)+,(a1)+
        endr
        dbra d1,.copy
        cmp.l #6,session_phase
        bhs .return
        cmp.l #5,session_phase
        beq draw_options
        tst.l session_phase
        beq .mark_main
        cmp.l #1,session_phase
        beq .mark_kart
        move.l track_choice,d0
        cmp.l #3,d0
        blo .local
        subq.l #3,d0
.local:
        mulu.w #100,d0
        add.l #8*320+23,d0
        moveq #69,d1
        move.w #132,d2
        bra menu_box
.mark_kart:
        move.l kart_class,d0
        mulu.w #210,d0
        add.l #190*320+14,d0
        moveq #80,d1
        bra thick_line
.mark_main:
        move.l main_choice,d0
        lea marks,a0
        move.l (a0,d0.l*4),d0
        moveq #79,d1
        moveq #65,d2
        bra menu_box
phase_art: dc.b 2,4,5,7,7,3,0,1
marks: dc.l 32*320+15,9*320+119,32*320+225,125*320+7,125*320+232
menu_box:
        lea chunky,a0
        adda.l d0,a0
        move.l session_palette_id,d0
        lea session_white,a1
        move.b (a1,d0.l),d0
        move.w d1,d3
        move.l a0,a1
.edge:
        move.b d0,(a0)
        move.b d0,(a0,d1.w)
        lea 320(a0),a0
        subq.w #1,d2
        bne .edge
.horizontal:
        move.b d0,(a0)+
        move.b d0,(a1)+
        dbra d3,.horizontal
        rts
thick_line:
        movem.l d0-d1,-(sp)
        bsr menu_line
        movem.l (sp)+,d0-d1
        add.l #320,d0
menu_line:
        lea chunky,a0
        adda.l d0,a0
        move.l session_palette_id,d0
        lea session_white,a1
        move.b (a1,d0.l),d0
        subq.w #1,d1
.loop:
        move.b d0,(a0)+
        dbra d1,.loop
        rts
select_palette:
        cmp.l session_palette_id,d0
        beq .done
        move.l d0,session_palette_id
        lea palettes,a0
        move.l (a0,d0.l*4),session_palette_ptr
        st session_palette_dirty
.done:
        rts
menu_arrows:
        cmp.b #$4f,d6
        beq .prev
        cmp.b #$4c,d6
        beq .prev
        cmp.b #$4d,d6
        beq .next
        cmp.b #$4e,d6
        bne .done
.next:
        addq.l #1,(a2)
        cmp.l (a2),d2
        bge .done
        clr.l (a2)
        rts
.prev:
        subq.l #1,(a2)
        bpl .done
        move.l d2,(a2)
.done:
        rts
draw_options:
        lea opt_detail,a0
        move.l #46*320+40,d0
        bsr session_text
        lea opt_filter,a0
        move.l #68*320+40,d0
        bsr session_text
        lea opt_audio,a0
        move.l #90*320+40,d0
        bsr session_text
        lea opt_back,a0
        move.l #112*320+40,d0
        bsr session_text
        lea opt_quit,a0
        move.l #134*320+40,d0
        bsr session_text
        lea opt_help,a0
        move.l #168*320+40,d0
        bsr session_text
        lea opt_keys,a0
        move.l #182*320+40,d0
        bsr session_text
        lea detail1,a0
        tst.b resolution_requested
        beq .detail
        lea detail2,a0
.detail:
        move.l #46*320+192,d0
        bsr session_text
        moveq #0,d1
        move.b mip_enabled,d1
        lea filter_names,a0
        move.l (a0,d1.l*4),a0
        move.l #68*320+192,d0
        bsr session_text
        move.b sound_choice,d1
        lea audio_names,a0
        move.l (a0,d1.l*4),a0
        move.l #90*320+192,d0
        bsr session_text
        move.l menu_option,d0
        mulu.w #7040,d0
        add.l #54*320+40,d0
        moveq #108,d1
        bra menu_line
filter_names: dc.l opt_off,opt_strong,opt_extra
audio_names: dc.l song1,song2,song3,song4,song5,effects_label,opt_off
opt_detail: dc.b 'DETAIL',0
opt_filter: dc.b 'GROUND FILTER',0
opt_audio: dc.b 'RACE AUDIO',0
opt_back: dc.b 'USE OPTIONS',0
opt_quit: dc.b 'QUIT TO WORKBENCH',0
opt_help: dc.b 'UP/DOWN SELECT     LEFT/RIGHT CHANGE',0
opt_keys: dc.b 'RETURN CONFIRM     BACKSPACE MENU',0
detail1: dc.b '1X1',0
detail2: dc.b '2X2',0
opt_off: dc.b 'OFF',0
opt_strong: dc.b 'STRONG',0
opt_extra: dc.b 'EXTRA',0
song1: dc.b 'MUSIC 1',0
song2: dc.b 'MUSIC 2',0
song3: dc.b 'MUSIC 3',0
song4: dc.b 'MUSIC 4',0
song5: dc.b 'MUSIC 5',0
effects_label: dc.b 'ENGINE AND SFX',0
        even
show_results:
        move.l #4,session_phase
        lea chunky+48*320+32,a0
        moveq #105,d1
.row:
        moveq #63,d0
.col:
        clr.l (a0)+
        dbra d0,.col
        lea 64(a0),a0
        dbra d1,.row
        move.l #51*320+36,d0
        move.w #248,d1
        moveq #99,d2
        bsr menu_box
        lea result_qual,a0
        tst.b qualifying
        bne .title
        lea result_finished,a0
        cmp.l #2,engine+$7950
        beq .title
        lea result_timeout,a0
.title:
        move.l #60*320+114,d0
        bsr session_text
        move.l engine+$7920,d0
        cmp.l #9,d0
        bls .lap
        moveq #9,d0
.lap:
        add.b #'0',d0
        move.b d0,result_pos+20
        tst.b qualifying
        beq .race
        bsr grid_address
        move.l engine+$5660,d0
        move.l d0,(a0)
        lea h17+$560,a1
        move.l (a1,d1.l),4(a0)
        add.b #'0',d0
        move.b d0,result_grid+10
        lea result_grid,a0
        move.l #77*320+72,d0
        bsr session_text
        lea result_last+12,a1
        move.l engine+$7930,d0
        bne .valid
        move.l #999999,d0
.valid:
        bsr session_time
        lea result_last,a0
        bra .time
.race:
        move.l engine+$d0b0,d0
        add.b #'0',d0
        move.b d0,result_pos+10
        lea result_pos,a0
        move.l #77*320+72,d0
        bsr session_text
        move.l engine+$7938,d0
        lea result_time+12,a1
        bsr session_time
        lea result_time,a0
.time:
        move.l #92*320+72,d0
        bsr session_text
        lea result_best+12,a1
        move.l engine+$7934,d0
        bsr session_time
        lea result_best,a0
        move.l #107*320+72,d0
        bsr session_text
        bsr record_address
        move.l (a0),d0
        lea result_record+12,a1
        bsr session_time
        lea result_record,a0
        move.l #119*320+72,d0
        bsr session_text
        lea result_actions,a0
        move.l #137*320+52,d0
        bra session_text
result_finished: dc.b 'RACE FINISHED',0
result_qual: dc.b 'QUALIFYING ENDED',0
result_timeout: dc.b 'TIME EXPIRED',0
result_grid: dc.b 'GRID SLOT 0',0
result_pos: dc.b 'POSITION  0   LAPS  0/5',0
result_last: dc.b 'LAST LAP    00:00.00',0
result_time: dc.b 'RACE TIME   00:00.00',0
result_best: dc.b 'BEST LAP    00:00.00',0
result_record: dc.b 'TRACK BEST  00:00.00',0
result_actions: dc.b 'R RESTART    RETURN MENU    ESC QUIT',0
        even
main_choice: dc.l 1
track_choice: dc.l 1
kart_class: dc.l 1
menu_option: dc.l 0
intro_ticks: dc.l 0
session_palette_id: dc.l -1
session_palette_ptr: dc.l palette7
session_palette_dirty: dc.b 0
qualifying: dc.b 0
grid_data:
        rept 12
        dc.l 6,9999
        endr
        include 'text.s'
        include 'menu_data.s'
