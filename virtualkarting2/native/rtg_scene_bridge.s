; Native scene compositor; replaces (does not follow) legacy race_frame1x1.
        section code,code
        dc.b 'VKRV'
        dc.l rtgv_legacy_fast,rtgv_render_scene,rtgv_framebuffer,rtgv_present_frame

rtgv_render_scene:
        lea h7+$5000,a0
        bsr low_texture_prepare
        bsr rtgv_render_scene_body
        bra mip_notice_rtg
rtgv_render_scene_body:
.native:
        move.l #low_texture,rtg_native_texture
        movem.l d2-d7/a2-a6,-(sp)
        moveq #1,d7
        tst.b resolution_active
        beq .step
        moveq #2,d7
.step:
.perspective:
        move.l d7,-(sp)
        moveq #0,d0
        move.b live_sky_mode,d0
        move.l d0,-(sp)
        pea rtgv_skymap
        move.l #71,-(sp)
        pea sky_cache
        pea race_track_lut
        pea h7+$5000
        pea h16
        pea engine+$c1b0
        move.l rtgv_surface,-(sp)
        pea rtgv_layout
        clr.l previous_panorama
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
        move.l config+40,d6
        beq .hud

.count:
        lea depth_order,a4
.object:
        move.l (a4),a0
        move.l d7,-(sp)
        pea race_track_lut
        move.l (a0),-(sp)
        pea 76(a0)
        move.l a0,-(sp)
        move.l rtgv_surface,-(sp)
        pea rtgv_layout
        jsr rtg_scene_object
        lea 28(sp),sp
        addq.l #8,a4
        subq.l #1,d6
        bne .object
.hud:
        tst.b flyover_active
        bne .done
        pea hud_lut
        pea heads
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
        move.l session_palette_ptr,rtgv_pending_palette
        move.l #chunky,rtgv_framebuffer
        tst.b rtgv_legacy_fast
        bne .done
        move.l rtgv_surface,rtgv_framebuffer
        cmp.l #3,session_phase
        beq .done
        bra rtgv_prepare_bitmap_frame
.done:
        rts
; VK2 stores two rows per original VK1 sky row. Extract the same even
; rows the 320x200 path uses, once when the selected track changes.
sky_cache_load:
        lea h7+$85000,a0
        lea sky_cache,a1
        moveq #70,d0
.row:
        move.w #159,d1
.copy:
        move.l (a0)+,(a1)+
        dbra d1,.copy
        lea 640(a0),a0
        dbra d0,.row
        rts
        dc.b 'V2HR'
        dc.l rtgv_width,rtgv_height,rtgv_surface,rtgv_layout,rtgv_legacy_fast
        dc.l rtgv_surface_open,rtgv_player_open,rtgv_hud_open,rtgv_skymap,rtg_sky_map
        dc.l rtgv_present_frame,rtgv_framebuffer,rtgv_pending_palette
        section rtgv_scene_state,bss
rtgv_scene_ready: ds.l 1
rtgv_skymap: ds.l 1920
rtgv_bitmap_active: ds.l 1
rtgv_bitmap_palette: ds.l 770
rtgv_legacy_fast: ds.l 1
rtgv_framebuffer: ds.l 1
rtgv_pending_palette: ds.l 1

sky_cache: ds.b 45440
