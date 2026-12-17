; Results overlay is drawn once when the original race state signals completion.
session_results:
        movem.l d2-d7/a2-a6,-(sp)
        lea chunky+52*320+32,a0
        moveq #99,d1
        move.b race_track_lut,d2
.row:
        move.w #255,d0
.col:
        move.b d2,(a0)+
        dbra d0,.col
        lea 64(a0),a0
        dbra d1,.row
        lea result_finished,a0
        tst.l session_mode
        bne .race_title
        lea result_qualifying,a0
        bra .title
.race_title:
        cmp.l #2,snapshot_main+$761c
        beq .title
        lea result_ended,a0
        cmp.l #1,snapshot_main+$761c
        bne .title
        lea result_timeout,a0
.title:
        move.l #61*320+112,d0
        bsr session_text
        tst.l session_mode
        bne .race_position
        move.l snapshot_main+$5254,d0
        add.b #'0',d0
        move.b d0,result_grid+10
        lea result_grid,a0
        move.l #79*320+64,d0
        bsr session_text
        lea result_last+12,a1
        move.l snapshot_main+$7600,d0
        bsr session_time
        lea result_last,a0
        bra .time_line
.race_position:
        move.l snapshot_main+$945c,d0
        add.b #'0',d0
        move.b d0,result_position+10
        move.l snapshot_main+$75f0,d0
        bpl .lap
        moveq #0,d0
.lap:
        cmp.l #5,d0
        ble .lap_valid
        moveq #5,d0
.lap_valid:
        add.b #'0',d0
        move.b d0,result_position+20
        lea result_position,a0
        move.l #79*320+64,d0
        bsr session_text
        lea result_time+12,a1
        move.l snapshot_main+$7608,d0
        bsr session_time
        lea result_time,a0
.time_line:
        move.l #94*320+64,d0
        bsr session_text
        lea result_best+12,a1
        move.l snapshot_main+$7604,d0
        bsr session_time
        lea result_best,a0
        move.l #107*320+64,d0
        bsr session_text
        bsr session_records_index
        lea result_record+12,a1
        lea snapshot_main+$3680,a0
        tst.l session_mode
        bne .record_source
        lea snapshot_main+$3668,a0
.record_source:
        move.l (a0,d0.l*4),d0
        cmp.l #$f0000,d0
        blo .record_valid
        move.l #999999,d0
.record_valid:
        bsr session_time
        lea result_record,a0
        move.l #120*320+64,d0
        bsr session_text
        lea result_controls,a0
        move.l #133*320+52,d0
        bsr session_text
        movem.l (sp)+,d2-d7/a2-a6
        rts
session_time:
        cmp.l #999999,d0
        blo .valid
        move.l #'--:-',(a1)+
        move.l #'-.--',(a1)+
        rts
.valid:
        move.l d0,d3
        divu.l #3000,d0
        move.l d0,d4
        mulu.l #3000,d4
        sub.l d4,d3
        bsr .two
        move.b #':',(a1)+
        move.l d3,d0
        divu.l #50,d0
        move.l d0,d4
        mulu.l #50,d4
        sub.l d4,d3
        bsr .two
        move.b #'.',(a1)+
        move.l d3,d0
        add.l d0,d0
.two:
        divu.w #10,d0
        move.w d0,d1
        add.b #'0',d1
        move.b d1,(a1)+
        swap d0
        add.b #'0',d0
        move.b d0,(a1)+
        rts
; a0 zero-terminated uppercase text, d0 pixel offset in 320x200 buffer.
session_text:
        movem.l d0-d7/a0-a4,-(sp)
        lea chunky,a1
        adda.l d0,a1
        move.b race_track_lut+255,d7
        ifd NATIVE_PRESENTATION
        cmp.l #6,session_palette_id
        bne .normal_white
        moveq #1,d7
        bra .char
.normal_white:
        endif
        cmp.l #4,session_palette_id
        bhs .char
        move.l session_palette_id,d0
        lea session_white,a2
        move.b (a2,d0.l),d7
.char:
        moveq #0,d0
        move.b (a0)+,d0
        beq .done
        sub.l #32,d0
        lsl.l #3,d0
        lea session_font,a2
        adda.l d0,a2
        move.l a1,a3
        moveq #6,d1
.row:
        move.b (a2)+,d2
        move.l a3,a4
        moveq #4,d3
.pixel:
        add.b d2,d2
        bcc .clear
        move.b d7,(a4)
.clear:
        addq.l #1,a4
        dbra d3,.pixel
        lea 320(a3),a3
        dbra d1,.row
        addq.l #6,a1
        bra .char
.done:
        movem.l (sp)+,d0-d7/a0-a4
        rts
result_finished: dc.b 'RACE FINISHED',0
result_qualifying: dc.b 'QUALIFY ENDED',0
result_grid: dc.b 'GRID SLOT:0',0
result_last: dc.b 'LAST LAP:   00:00.00',0
result_timeout: dc.b 'TIME EXPIRED',0
result_ended: dc.b 'RACE ENDED',0
result_position: dc.b 'POSITION: 0   LAPS: 0/5',0
result_time: dc.b 'RACE TIME:  00:00.00',0
result_best: dc.b 'BEST LAP:   00:00.00',0
result_record: dc.b 'TRACK BEST: 00:00.00',0
result_controls: dc.b 'R RESTART   M MENU   ESC QUIT',0
        even
        include 'session_font.i'
