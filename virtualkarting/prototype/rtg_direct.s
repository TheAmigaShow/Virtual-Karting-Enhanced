; Experimental direct indexed RTG frames. All graphics calls occur unlocked.
; Backend 1=CyberGraphX, 2=P96; screen-buffer safe/display messages gate reuse.
        section code,code
rtgd_open:
        movem.l d2-d7/a2-a6,-(sp)
        move.l rtgv_surface,rtgd_fast
        move.l rtgv_layout+8,rtgd_fast_pitch
        move.l $4.w,a6
        lea rtgd_p96_name,a1
        moveq #2,d0
        jsr -552(a6)
        move.l d0,rtgd_lib
        beq .cgx
        move.l #2,rtgd_backend
        bra .allocate
.cgx:
        lea rtgd_cgx_name,a1
        moveq #40,d0
        jsr -552(a6)
        move.l d0,rtgd_lib
        beq .done
        move.l #1,rtgd_backend
.allocate:
        move.l $4.w,a6
        jsr -666(a6)
        move.l d0,rtgd_port
        beq .failed
        move.l intuitionbase,a6
        move.l rtg_screen,a0
        suba.l a1,a1
        moveq #1,d0
        jsr -768(a6)
        move.l d0,rtgd_original
        move.l d0,rtgd_front
        beq .failed
        move.l rtg_screen,a0
        suba.l a1,a1
        moveq #0,d0
        jsr -768(a6)
        move.l d0,rtgd_other
        move.l d0,rtgd_back
        beq .failed
        move.l rtgd_original,a0
        bsr .ports
        move.l rtgd_other,a0
        bsr .ports
        move.l rtgd_other,a0
        move.l (a0),a0
        bsr rtgd_lock
        tst.l d0
        beq .failed
        bsr rtgd_unlock
        st rtgd_enabled
        move.l #1,rtgd_status
        bra .done
.ports:
        move.l 4(a0),a0
        move.l rtgd_port,22(a0) ; DBufInfo.SafeMessage.mn_ReplyPort
        move.l rtgd_port,54(a0) ; DBufInfo.DispMessage.mn_ReplyPort
        rts
.failed:
        move.l rtgd_backend,d7
        bsr rtgd_close
        cmp.l #2,d7
        bne .done
        move.l $4.w,a6
        bra .cgx
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
; Lock a0 bitmap. d0=valid indexed mapping. Never retain the address unlocked.
rtgd_lock:
        movem.l d2-d7/a2-a6,-(sp)
        move.l a0,rtgd_bitmap
        clr.l rtgd_handle
        cmp.l #2,rtgd_backend
        beq .p96
        lea rtgd_tags,a1
        move.l rtgd_lib,a6
        jsr -168(a6)
        move.l d0,rtgd_handle
        beq .bad
        tst.l rtgd_format
        bne .invalid
        cmp.l #1,rtgd_bpp
        bne .invalid
        cmp.l #8,rtgd_depth
        bne .invalid
        bra .size
.p96:
        move.l rtgd_lib,a6
        moveq #8,d0             ; P96BMA_ISP96
        jsr -42(a6)
        tst.l d0
        beq .bad
        move.l rtgd_bitmap,a0
        moveq #0,d0
        jsr -42(a6)
        move.l d0,rtgd_width
        move.l rtgd_bitmap,a0
        moveq #1,d0
        jsr -42(a6)
        move.l d0,rtgd_height
        move.l rtgd_bitmap,a0
        lea rtgd_ri,a1
        moveq #12,d0
        jsr -48(a6)
        move.l d0,rtgd_handle
        beq .bad
        cmp.l #1,rtgd_ri+8      ; RGBFB_CLUT
        bne .invalid
        move.l rtgd_ri,rtgd_base
        moveq #0,d0
        move.w rtgd_ri+4,d0
        move.l d0,rtgd_pitch
.size:
        move.l rtgd_width,d0
        cmp.l rtgv_width,d0
        blo .invalid
        move.l rtgd_height,d0
        cmp.l rtgv_height,d0
        blo .invalid
        move.l rtgd_pitch,d0
        cmp.l rtgv_width,d0
        blo .invalid
        cmp.l #32768,d0
        bhi .invalid
        tst.b rtgv_legacy_fast
        beq .base
        cmp.l #320,d0           ; legacy spans have fixed pitch
        bne .invalid
.base:
        tst.l rtgd_base
        beq .invalid
        moveq #1,d0
        bra .done
.invalid:
        bsr rtgd_unlock
.bad:
        moveq #0,d0
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgd_unlock:
        movem.l d0-d1/a0-a1/a6,-(sp)
        move.l rtgd_handle,d0
        beq .done
        move.l rtgd_lib,a6
        cmp.l #2,rtgd_backend
        beq .p96
        move.l d0,a0
        jsr -174(a6)
        bra .clear
.p96:
        move.l rtgd_bitmap,a0
        jsr -54(a6)
.clear:
        clr.l rtgd_handle
        clr.l rtgd_base
.done:
        movem.l (sp)+,d0-d1/a0-a1/a6
        rts
rtgd_begin:
        movem.l d2-d7/a2-a6,-(sp)
        moveq #0,d0
        tst.b rtgd_enabled
        beq .done
        move.l rtgd_back,a0
        move.l (a0),a0
        bsr rtgd_lock
        tst.l d0
        beq .done
        move.l rtgd_base,rtgv_surface
        move.l rtgd_pitch,rtgv_layout+8
        move.l rtgd_base,live_frame_config+16
        move.l rtgd_base,live_affine_config+28
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgd_end:
        tst.l rtgd_handle
        beq .done
        move.l rtgd_fast,rtgv_surface
        move.l rtgd_fast_pitch,rtgv_layout+8
        move.l #chunky,live_frame_config+16
        move.l #chunky,live_affine_config+28
        bsr rtgd_unlock
        st rtgd_rendered
        addq.l #1,rtgd_frames
.done:
        rts
; target a1; both replies must arrive before another flip or bitmap reuse.
rtgd_flip:
        movem.l d2-d7/a2-a6,-(sp)
        move.l a1,a4
.retry:
        move.l intuitionbase,a6
        move.l rtg_screen,a0
        move.l a4,a1
        jsr -780(a6)
        tst.l d0
        bne .accepted
        move.l gfxbase,a6
        jsr -270(a6)
        bra .retry
.accepted:
        moveq #2,d7
.wait:
        move.l $4.w,a6
        move.l rtgd_port,a0
        jsr -384(a6)            ; WaitPort
        move.l rtgd_port,a0
        jsr -372(a6)            ; GetMsg (not ReplyMsg: these are replies)
        tst.l d0
        beq .wait
        subq.l #1,d7
        bne .wait
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgd_present:
        clr.b rtgd_flipped
        movem.l d2-d7/a2-a6,-(sp)
        moveq #0,d0
        tst.b rtgd_rendered
        beq .done
        cmp.l #3,session_phase
        bne .done
        tst.b rtgv_scene_ready
        beq .done
        move.l rtgd_back,a1
        bsr rtgd_flip
        move.l rtgd_front,d0
        move.l rtgd_back,rtgd_front
        move.l d0,rtgd_back
        ; AROS maintains a palette per bitmap; refresh the newly selected map.
        ; Kept in presentation cost, outside the bitmap lock.
        move.l gfxbase,a6
        move.l rtg_screen,a0
        lea 44(a0),a0
        move.l rtgv_pending_palette,a1
        tst.b rtgv_transition_hidden
        beq .load_palette
        lea rtgv_black_palette,a1
.load_palette:
        jsr -882(a6)
        st rtgd_flipped
        moveq #1,d0
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
; Diagnostic/export only: one copy at exit, never a per-frame staging copy.
rtgd_snapshot:
        movem.l d2-d7/a2-a6,-(sp)
        tst.b rtgd_enabled
        beq .done
        move.l rtgd_front,a0
        move.l (a0),a0
        bsr rtgd_lock
        tst.l d0
        beq .done
        move.l rtgd_base,a0
        move.l rtgd_fast,a1
        move.l rtgv_height,d7
.row:
        move.l rtgv_width,d6
        move.l a0,a2
        move.l a1,a3
.pixel:
        move.b (a2)+,(a3)+
        subq.l #1,d6
        bne .pixel
        adda.l rtgd_pitch,a0
        adda.l rtgd_fast_pitch,a1
        subq.l #1,d7
        bne .row
        bsr rtgd_unlock
        move.l rtgd_fast,rtgv_framebuffer
.done:
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgd_close:
        movem.l d0-d7/a0-a6,-(sp)
        bsr rtgd_unlock
        tst.b rtgd_enabled
        beq .free
        move.l rtgd_front,d0
        cmp.l rtgd_original,d0
        beq .free
        move.l rtgd_original,a1
        bsr rtgd_flip
.free:
        clr.b rtgd_enabled
        move.l intuitionbase,a6
        move.l rtgd_other,d0
        beq .original
        move.l d0,a1
        move.l rtg_screen,a0
        jsr -774(a6)
        clr.l rtgd_other
.original:
        move.l rtgd_original,d0
        beq .port
        move.l d0,a1
        move.l rtg_screen,a0
        jsr -774(a6)
        clr.l rtgd_original
.port:
        move.l $4.w,a6
        move.l rtgd_port,d0
        beq .library
        move.l d0,a0
        jsr -672(a6)
        clr.l rtgd_port
.library:
        move.l rtgd_lib,d0
        beq .done
        move.l d0,a1
        jsr -414(a6)
        clr.l rtgd_lib
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
        section rtgd_data,data
rtgd_p96_name: dc.b 'Picasso96API.library',0
rtgd_cgx_name:
        ifd RTGD_AROS_TEST
        dc.b 'DH0:DirectLibs/cybergraphics.library',0
        else
        dc.b 'cybergraphics.library',0
        endif
        even
rtgd_tags:
        dc.l $84001001,rtgd_width,$84001002,rtgd_height
        dc.l $84001003,rtgd_depth,$84001004,rtgd_format
        dc.l $84001005,rtgd_bpp,$84001006,rtgd_pitch
        dc.l $84001007,rtgd_base,0,0
rtgd_name: dc.b 'PROGDIR:direct-status.bin',0
        even
        section rtgd_state,bss
rtgd_status: ds.l 1
rtgd_backend: ds.l 1
rtgd_frames: ds.l 1
rtgd_enabled: ds.l 1
rtgd_rendered: ds.l 1
rtgd_flipped: ds.l 1
rtgd_lib: ds.l 1
rtgd_port: ds.l 1
rtgd_original: ds.l 1
rtgd_other: ds.l 1
rtgd_front: ds.l 1
rtgd_back: ds.l 1
rtgd_fast: ds.l 1
rtgd_fast_pitch: ds.l 1
rtgd_handle: ds.l 1
rtgd_bitmap: ds.l 1
rtgd_width: ds.l 1
rtgd_height: ds.l 1
rtgd_depth: ds.l 1
rtgd_format: ds.l 1
rtgd_bpp: ds.l 1
rtgd_pitch: ds.l 1
rtgd_base: ds.l 1
rtgd_ri: ds.l 3
