; Keyboard navigation over recovered original menu artwork.
session_menu_arrows:
        cmp.b #$4f,d6
        beq .previous
        cmp.b #$4c,d6
        beq .previous
        cmp.b #$4e,d6
        beq .next
        cmp.b #$4d,d6
        bne .done
.next:
        addq.l #1,(a2)
        cmp.l (a2),d2
        bge .done
        clr.l (a2)
        rts
.previous:
        subq.l #1,(a2)
        bpl .done
        move.l d2,(a2)
.done:
        rts
session_main_mark:
        move.l session_main_choice,d0
        lea session_main_marks,a0
        move.l (a0,d0.l*4),d0
        moveq #72,d1
        bra session_menu_line
session_main_marks:
        dc.l 94*320+18,71*320+122,94*320+229,192*320+12,192*320+235
session_menu_line:
        lea chunky,a0
        adda.l d0,a0
        lea session_white,a1
        move.l session_palette_id,d0
        move.b (a1,d0.l),d0
        subq.w #1,d1
.line:
        move.b d0,(a0)+
        dbra d1,.line
        rts
session_options_input:
        cmp.b #$13,d6
        bne .navigate
        ifd PERSIST_SETTINGS
        bsr settings_defaults
        else
        clr.l session_view
        clr.l session_manual
        endif
.navigate:
        cmp.b #$4c,d6
        beq .row
        cmp.b #$4d,d6
        bne .change
.row:
        lea session_option,a2
        ifd NATIVE_PRESENTATION
        moveq #5,d2
        else
        moveq #2,d2
        endif
        bra session_menu_arrows
.change:
        cmp.b #$4f,d6
        beq .toggle
        cmp.b #$4e,d6
        beq .toggle
        cmp.b #$44,d6
        bne .done
        ifd NATIVE_PRESENTATION
        cmp.l #3,session_option
        beq presentation_open_title
        cmp.l #4,session_option
        beq presentation_open_credits
        cmp.l #5,session_option
        bne .not_quit
        st quit_state
        rts
.not_quit:
        endif
        cmp.l #2,session_option
        bne .toggle
        clr.l session_phase
        clr.l driving_keys
        rts
.toggle:
        tst.l session_option
        bne .gears
        eor.l #1,session_view
        rts
.gears:
        cmp.l #1,session_option
        bne .done
        eor.l #1,session_manual
.done:
        rts
session_options_draw:
        ; Keep the recovered view/gears artwork; show only supported controls
        ; below it. Mouse/analogue/demo and legacy disk options are not exposed.
        lea chunky+76*320,a0
        move.w #9919,d0
.clear:
        clr.l (a0)+
        dbra d0,.clear
        move.l session_view,d0
        mulu.l #68,d0
        add.l #31*320+52,d0
        moveq #52,d1
        bsr session_menu_line
        move.l session_manual,d0
        mulu.l #68,d0
        add.l #69*320+52,d0
        moveq #52,d1
        bsr session_menu_line
        ifd NATIVE_PRESENTATION
        lea session_back,a0
        move.l #86*320+16,d0
        bsr session_text
        lea presentation_title_label,a0
        move.l #102*320+16,d0
        bsr session_text
        lea presentation_credits_label,a0
        move.l #118*320+16,d0
        bsr session_text
        lea presentation_quit_label,a0
        move.l #134*320+16,d0
        bsr session_text
        lea session_options_help,a0
        move.l #151*320+16,d0
        bsr session_text
        lea session_defaults_help,a0
        move.l #163*320+16,d0
        bsr session_text
        lea presentation_controls_help,a0
        move.l #175*320+16,d0
        bsr session_text
        lea presentation_mode_help,a0
        move.l #187*320+16,d0
        bsr session_text
        move.l session_option,d0
        lea session_option_marks,a0
        move.l (a0,d0.l*4),d0
        moveq #8,d1
        bra session_menu_line
session_option_marks: dc.l 38*320+4,74*320+4,94*320+16,110*320+16,126*320+16,142*320+16
presentation_title_label: dc.b 'SHOW TITLE SCREEN',0
presentation_credits_label: dc.b 'ORIGINAL CREDITS',0
presentation_quit_label: dc.b 'QUIT TO WORKBENCH',0
presentation_controls_help: dc.b 'RETURN/FIRE SELECT   Z/X MANUAL GEARS',0
        ifd LIVE_RACE
presentation_mode_help: dc.b '1/2 PIXELS  TAB PAL/NTSC  ESC SAVE+QUIT',0
        else
presentation_mode_help: dc.b '1:1X1  2:2X2   ESC QUITS AND SAVES',0
        endif
session_back: dc.b 'RETURN TO MAIN MENU',0
session_options_help: dc.b 'UP/DOWN SELECT  LEFT/RIGHT CHANGE',0
session_defaults_help: dc.b 'R RESET ALL SAVED OPTIONS',0
        even
        else
        lea session_keyboard,a0
        move.l #86*320+16,d0
        bsr session_text
        lea session_gear_help,a0
        move.l #101*320+16,d0
        bsr session_text
        lea session_back,a0
        move.l #124*320+16,d0
        bsr session_text
        lea session_options_help,a0
        move.l #146*320+16,d0
        bsr session_text
        lea session_defaults_help,a0
        move.l #161*320+16,d0
        bsr session_text
        ifd PERSIST_SETTINGS
        lea session_resolution_help,a0
        move.l #174*320+16,d0
        bsr session_text
        endif
        lea session_quit_help,a0
        move.l #185*320+16,d0
        bsr session_text
        move.l session_option,d0
        lea session_option_marks,a0
        move.l (a0,d0.l*4),d0
        moveq #8,d1
        bra session_menu_line
session_option_marks: dc.l 38*320+4,74*320+4,132*320+16
session_keyboard: dc.b 'DRIVING: ARROWS OR JOYSTICK',0
session_gear_help: dc.b 'MANUAL GEARS: Z DOWN / X UP',0
session_back: dc.b 'RETURN TO MAIN MENU',0
session_options_help: dc.b 'UP/DOWN SELECT  LEFT/RIGHT CHANGE',0
        ifd PERSIST_SETTINGS
session_defaults_help: dc.b 'R RESET ALL SAVED OPTIONS',0
session_resolution_help: dc.b '1: 1X1 / 2: 2X2  PIXEL SIZE',0
session_quit_help: dc.b 'ESC QUITS AND SAVES',0
        else
session_defaults_help: dc.b 'R DEFAULTS  RETURN CONFIRMS',0
session_quit_help: dc.b 'ESC QUITS AND SAVES RECORDS',0
        endif
        even
        endif
session_manual_shift:
        cmp.l #3,session_phase
        bne .done
        tst.b flyover_active
        bne .done
        tst.l session_manual
        beq .done
        tst.l snapshot_main+$9460
        bgt .done
        cmp.b #$31,d6              ; Z: original gear down routine.
        bne .up
        lea snapshot_main+$bcb0,a0
        bra fresh_call
.up:
        cmp.b #$32,d6              ; X: original gear up routine.
        bne .done
        lea snapshot_main+$bc36,a0
        bra fresh_call
.done:
        rts
session_seed_qualifying:
        ; Recompute the original qualifying-derived grid/difficulty from the
        ; saved qualifying PB, without inheriting a captured session's ranking.
        bsr session_records_index
        lea snapshot_main+$3668,a0
        move.l (a0,d0.l*4),d1
        move.l session_track,d0
        tst.l session_class
        bne .class
        addq.l #3,d0
.class:
        lea snapshot_h16+$7e4,a0
        move.l d1,(a0,d0.l*4)
        move.l d1,snapshot_main+$7604
        move.l #1,snapshot_main+$75f0
        lea snapshot_main+$4cd4,a0
        bsr fresh_call
        move.l #999999,snapshot_main+$7604
        move.l #-1,snapshot_main+$75f0
        rts
        dc.b 'VKMN'
        dc.l session_main_choice,session_mode,session_view,session_manual
        dc.l session_option,session_seed_qualifying
session_write_menu_status:
        lea session_menu_report,a0
        move.l session_main_choice,(a0)+
        move.l session_mode,(a0)+
        move.l session_view,(a0)+
        move.l session_manual,(a0)+
        move.l session_option,(a0)+
        move.l snapshot_main+$761c,(a0)+
        move.l snapshot_main+$9408,(a0)+
        move.l snapshot_main+$5254,(a0)+
        move.l #session_menu_report_name,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .done
        move.l d0,d7
        move.l d0,d1
        move.l #session_menu_report,d2
        moveq #32,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.done:
        rts
session_menu_report: dcb.l 8,0
session_menu_report_name: dc.b 'PROGDIR:menu-status.bin',0
        even
