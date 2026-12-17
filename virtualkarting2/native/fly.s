; One original FS command per simulation tick. Reload the pristine grid
; on completion so the camera never changes racing or qualifying state.
        section code,code
        dc.b 'V2FL'
        dc.l fly_begin,fly_step,flyover_active,fly_pending,fly_finish
fly_begin:
        clr.b fly_pending
        st flyover_active
        jsr engine+$700a
        moveq #0,d0
        move.b current_track,d0
        lea scripts,a0
        move.l (a0,d0.l*8),engine+$6af8
        move.l 4(a0,d0.l*8),h18+$1000
        clr.l engine+$6af4
        st engine+$c4fd
        st engine+$7960
        clr.b engine+$5e4c
        clr.b engine+$7955
        move.l #500000,engine+$c080
        move.l #100000,engine+$c08c
        bra fly_camera
fly_step:
        move.l engine+$6af4,d0
        cmp.l h18+$1000,d0
        bhs fly_finish
        jsr engine+$c1ca
        bra fly_camera
fly_camera:
        move.l engine+$c080,-(sp)
        cmp.l #7000,engine+$c080
        bge .project
        move.l #7000,engine+$c080
.project:
        jsr engine+$70ce
        move.l (sp)+,engine+$c080
        rts
fly_finish:
        clr.b flyover_active
        bsr reset_engine
        bsr race_audio_reset
        bsr live_clock_update
        clr.l clock_accum
        bra step
fly_pending: dc.b 0,0
        include 'scripts.s'
