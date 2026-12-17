; Cached palette translation for the static 512x1024 ground texture.
; a0=source. Original texture remains intact for original logic and 1x1.
; session_load_track invalidates and prepares this before gameplay.
low_texture_prepare:
        cmpa.l low_texture_source,a0
        beq .done
        movem.l d0-d2/a0-a2,-(sp)
        move.l a0,low_texture_source
        lea low_texture,a1
        lea race_track_lut,a2
        moveq #0,d0
        move.w #65535,d1
.loop:
        rept 8
        move.b (a0)+,d0
        move.b (a2,d0.w),(a1)+
        endr
        dbra d1,.loop
        movem.l (sp)+,d0-d2/a0-a2
.done:
        rts
        section low_texture_state,bss
low_texture_source: ds.l 1
low_texture: ds.b $80000
        section code,code
