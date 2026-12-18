        section code,code
        include 'sfx_task.s'
        include 'audio2.s'
        include 'music2.s'
        section code,code
session_copy_bytes:
        lsr.l #1,d0
        subq.l #1,d0
.copy:
        move.w (a0)+,(a1)+
        dbra d0,.copy
        rts
; Paula commands in the original code now point into custom_shadow.
; At the last write A0 holds the original sequence of sample descriptors.
impact:
        move.w d2,custom_shadow+$9a
        tst.b impact_held
        bne .held
        move.l a0,audio_effect_table
        st audio_effect_pending
.held:
        st impact_this_tick
        rts
bestlap:
        move.w d3,custom_shadow+$9a
        move.l a0,audio_effect_table
        st audio_effect_pending
        jmp engine+$c840
hazard:
        move.w d2,custom_shadow+$9a
        tst.b hazard_held
        bne .held
        move.l a0,audio_effect_table
        st audio_effect_pending
.held:
        st hazard_this_tick
        jmp engine+$d6dc
; Smooth just the player loop at the 50 Hz physics cadence. Keep the raw
; Paula shadow intact. First valid target after a reset seeds the Q8 state.
pitch_tick:
        moveq #0,d0
        move.w custom_shadow+$a6,d0
        cmp.w #124,d0
        blo .clear
        lsl.l #8,d0
        move.l pitch_q8,d1
        beq .store
        sub.l d1,d0
        asr.l #2,d0
        add.l d1,d0
.store:
        move.l d0,pitch_q8
        add.l #128,d0
        lsr.l #8,d0
        move.w d0,pitch_out
        rts
.clear:
        clr.l pitch_q8
        clr.w pitch_out
        rts
pitch_q8: dc.l 0
pitch_out: dc.w 0
race_audio_reset:
        clr.l pitch_q8
        clr.w pitch_out
        clr.l impact_held
        clr.b audio_effect_pending
        clr.l custom_shadow+$a6
        clr.l custom_shadow+$b6
        move.l #$012c0000,custom_shadow+$d6
        rts
session_sound_choose:
        moveq #0,d0
        move.b sound_choice,d0
        cmp.l #3,session_phase
        beq .drive
        cmp.b #6,d0
        beq .return
        cmp.b #5,d0
        blo .return
        moveq #0,d0
        rts
.drive:
        tst.b flyover_active
        beq .race
        cmp.b #6,d0
        beq .return
        moveq #3,d0
        tst.b qualifying
        bne .return
        moveq #4,d0
        rts
.race:
        cmp.b #5,d0
        bne .return
        tst.b engine+$7957
        beq .return
        moveq #6,d0
.return:
        rts
        dc.b 'V2AU'
        dc.l sound_choice,h11,session_phase,impact,bestlap,hazard
impact_held: dc.b 0
impact_this_tick: dc.b 0
hazard_held: dc.b 0
hazard_this_tick: dc.b 0
sound_choice: dc.b 5,0
