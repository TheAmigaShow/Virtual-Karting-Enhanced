; Native scene compositor; replaces (does not follow) legacy race_frame1x1.
        section code,code
        dc.b 'VKRV'
        dc.l rtgv_legacy_fast,rtgv_render_scene,rtgv_framebuffer,rtgv_present_frame

rtgv_render_scene:
        bsr rtgd_begin
        bsr rtgv_render_scene_body
        bsr mip_notice_rtg
        bsr rtgd_end
        rts
rtgv_render_scene_body:
        tst.b rtgv_legacy_fast
        beq .native
        lea live_frame_config,a0
        bsr race_frame1x1
        st rtgv_scene_ready
        rts
.native:
        move.l #low_texture,rtg_native_texture
        movem.l d2-d7/a2-a6,-(sp)
        moveq #1,d7
        tst.b resolution_active
        beq .step
        moveq #2,d7
.step:
        tst.b live_affine_mode
        beq .perspective
        move.l d7,-(sp)
        pea race_track_lut
        move.l live_affine_config+24,-(sp)
        pea live_affine_config
        move.l rtgv_surface,-(sp)
        pea rtgv_layout
        jsr rtg_scene_affine
        lea 24(sp),sp
        bra .objects
.perspective:
        move.l d7,-(sp)
        moveq #0,d0
        move.b live_sky_mode,d0
        move.l d0,-(sp)
        pea rtgv_skymap
        move.l #71,-(sp)
        move.l snapshot_main+$c2ae,-(sp)
        pea race_track_lut
        move.l snapshot_main+$c83e,-(sp)
        move.l snapshot_main+$c864,-(sp)
        pea snapshot_main+$8494
        move.l rtgv_surface,-(sp)
        pea rtgv_layout
        jsr rtg_scene_background
        tst.b mip_enabled
        beq .mip_edges_done
        cmp.l #2,d7
        bne .mip_edges_done
        move.l rtgv_width,d0
        or.l rtgv_height,d0
        btst #0,d0
        beq .mip_edges_done
        jsr mip_edge_filter
.mip_edges_done:
        lea 44(sp),sp
.objects:
        move.l live_object_count,d6
        beq .hud
        cmp.l #32,d6
        bls .count
        moveq #32,d6
.count:
        lea live_objects,a4
.object:
        move.l d7,-(sp)
        pea race_track_lut
        move.l (a4),-(sp)
        pea 76(a4)
        move.l a4,-(sp)
        move.l rtgv_surface,-(sp)
        pea rtgv_layout
        jsr rtg_scene_object
        lea 28(sp),sp
        lea 84(a4),a4
        subq.l #1,d6
        bne .object
.hud:
        tst.b flyover_active
        bne .done
        pea hud_lut
        pea live_heads
        move.l rtgv_hud_pixels,-(sp)
        pea rtgv_hud_cache
        move.l rtgv_surface,-(sp)
        pea rtgv_layout
        jsr rtg_hud_lists
        lea 24(sp),sp
        bsr rtgv_player_draw
.done:
        st rtgv_scene_ready
        movem.l (sp)+,d2-d7/a2-a6
        rts
rtgv_present_frame:
        move.l rtgv_surface,rtgv_framebuffer
        cmp.l #3,session_phase
        bne .bitmap
        tst.b rtgv_scene_ready
        beq .bitmap
        move.l session_palette_ptr,rtgv_pending_palette
        tst.b rtgv_legacy_fast
        beq .done
        move.l #chunky,rtgv_framebuffer
        bra .done
.bitmap:
        bra rtgv_prepare_bitmap_frame
.done:
        rts
        section rtgv_scene_state,bss
rtgv_scene_ready: ds.l 1
rtgv_skymap: ds.l 1920
rtgv_bitmap_active: ds.l 1
rtgv_bitmap_palette: ds.l 770
rtgv_legacy_fast: ds.l 1
rtgv_framebuffer: ds.l 1
rtgv_pending_palette: ds.l 1
