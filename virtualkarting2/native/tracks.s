; F1..F6 queue a change in input.device. Only the rendering task switches data.
        section code,code
        dc.b 'V2TR'
        dc.l requested_track,current_track,restart_pending,select_track,low_texture_source
requested_track: dc.b 1
current_track: dc.b 1
select_track:
        clr.b restart_pending
        clr.w mip_notice_frames
        moveq #0,d0
        move.b requested_track,d0
        cmp.b #5,d0
        bhi .done
        cmp.b current_track,d0
        beq .select_bank
        move.b d0,current_track
        lsl.l #4,d0
        lea circuits,a5
        adda.l d0,a5
        move.l (a5),a0
        lea h7+$5000,a1
        jsr h22+$117e
        clr.l low_texture_source
        bsr load_mips
        move.l 4(a5),a0
        lea h12,a1
        move.w #1023,d0
.map:
        move.l (a0)+,(a1)+
        dbra d0,.map
.select_bank:
        moveq #0,d0
        move.b current_track,d0
        lsl.l #4,d0
        lea circuits,a5
        adda.l d0,a5
        tst.l kart_class
        bne .high
        lsr.l #1,d0
        lea low_banks,a5
        adda.l d0,a5
        move.l (a5),a0
        move.l 4(a5),d0
        bra .load
.high:
        move.l 8(a5),a0
        move.l 12(a5),d0
.load:
        lea h8,a1

        subq.l #1,d0
.bank:
        move.w (a0)+,(a1)+
        dbra d0,.bank
        lea h8,a0
        moveq #4,d0
.offsets:
        add.l #h8+40,(a0)+
        dbra d0,.offsets
.same:
        lea pristine,a0
        lea engine,a1
        bsr transfer
        moveq #0,d0
        move.b current_track,d0
        lea group1,a0
        cmp.b #3,d0
        blo .group
        subq.l #3,d0
        lea group2,a0
.group:
        move.l d0,engine+$7948
        move.l #7000,engine+$4604
        move.l #7000,engine+$4608
        move.l #7000,engine+$460c
        lea h20,a1
        move.w #143,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        move.b h7+$9b593,engine+$10167
        tst.l kart_class
        sne engine+$795f
        jsr engine+$b43c
        move.l engine+$c070,d0
        swap d0
        and.l #1023,d0
        move.l d0,engine+$c1c0
        ; Install per-disk, per-class qualifying results after restoring h17.
        bsr grid_address
        lea h17+$560,a1
        move.l (a0),24(a1,d1.l)
        move.l 4(a0),(a1,d1.l)
        move.l (a0),engine+$5660
        move.l (a0),engine+$d0b0
        tst.b qualifying
        beq .race
        st engine+$7960
        clr.b engine+$5e4c
        bra .done
.race:
        jsr engine+$5a68
.done:
        rts
        include 'circuits.s'
