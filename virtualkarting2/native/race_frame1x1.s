; 68030 per-frame bridge: evolving original state -> 320x200 indexed Fast RAM.
; a0 -> ten pointers: camera, trig, texture, original 256x100 buffer,
; destination, track LUT256, HUD heads8, HUD LUT128, cockpit descriptors3,
; cockpit LUT16, followed by object count and pointer to (part address, depth) pairs. Source assets and pointers must remain valid for this call.
; Uses a normal CPU stack. Preserves d2-d7/a2-a6. No hardware/OS access.
; Ground and scaled objects are sampled at 1x1; clean sky art is doubled.
; Draw objects in stable far-to-near order, before palette remap and HUD.
        section code,code
        dc.l race_frame1x1
race_frame1x1:
        movem.l d2-d7/a2-a6,-(sp)
        move.l a0,a3
        move.l 20(a3),a5
        ifd SCENE_PROFILE
        bsr scene_profile_begin
        endif
        tst.b resolution_active
        beq .full_scene
        bsr scene_low
        ifd PERF_PROFILE
        move.l d0,-(sp)
        moveq #2,d0
        bsr profile_render_mark
        move.l (sp)+,d0
        endif
        bra .objects_done
.full_scene:
        ifd DIRECT_AFFINE
        tst.b live_affine_mode
        beq .perspective
        lea live_affine_config,a0
        bsr affine_clipped1x1
        bra .background_done
.perspective:
        endif
        ifd VK2_FILTER
        move.l 8(a3),a0
        bsr low_texture_prepare
        endif
        move.l 16(a3),a4
        adda.l #63680,a4
        moveq #0,d6
.row:
        move.l d6,d0
        sub.l #98,d0
        move.l (a3),a0
        move.l (a0),d1
        add.l d1,d1
        cmp.l d1,d0
        bge .sky
        movem.l d6-d7/a3,-(sp)
        move.l 4(a3),a1
        bsr vk_row1x1
        move.l a4,a0
        ifd VK2_FILTER
        lea low_texture,a1
        bsr vk_span1x1_fast
        else
        move.l 8(a3),a1
        bsr vk_span1x1_mapped
        endif
        movem.l (sp)+,d6-d7/a3
        bra .next
.sky:
        ifd SCENE_PROFILE
        tst.b scene_profile_sky_started
        bne .sky_profile_ready
        bsr scene_profile_sky
.sky_profile_ready:
        endif
        ifd DIRECT_SKY
        tst.b live_sky_mode
        beq .legacy_sky
        bsr live_sky_row
        bra .next
.legacy_sky:
        endif
        move.l d6,d0
        lsr.l #1,d0
        lsl.l #8,d0
        add.l #48,d0
        move.l 12(a3),a0
        adda.l d0,a0
        move.l a4,a1
        move.w #159,d1
        moveq #0,d0
.sky_pixel:
        move.b (a0)+,d0
        move.b (a5,d0.w),d0
        move.b d0,(a1)+
        move.b d0,(a1)+
        dbra d1,.sky_pixel
.next:
        suba.l #320,a4
        addq.l #1,d6
        cmp.l #200,d6
        blt .row
.background_done:
        ifd SCENE_PROFILE
        bsr scene_profile_objects
        endif
        move.l 40(a3),d7
        beq .objects_done
        move.l 44(a3),a4
        subq.l #1,d7
.object:
        move.l (a4),a0
        move.l 16(a3),a1
        move.l a5,a2
        bsr scale_1x1_topdown_mapped
        addq.l #8,a4
        dbra d7,.object
.objects_done:
        ifd SCENE_PROFILE
        tst.b resolution_active
        bne .scene_profile_finished
        bsr scene_profile_end
.scene_profile_finished:
        endif
        tst.b resolution_active
        bne .profile_scene_ready
        ifd PERF_PROFILE
        move.l d0,-(sp)
        moveq #1,d0
        bsr profile_render_mark
        move.l (sp)+,d0
        endif
        ifd PERF_PROFILE
        move.l d0,-(sp)
        moveq #2,d0
        bsr profile_render_mark
        move.l (sp)+,d0
        endif
.profile_scene_ready:
        ifd AGA_DIRECT_LOW
        tst.b resolution_active
        bne .frame_done
        endif
        ifd STARTUP_FLYOVER
        tst.b flyover_active
        bne .frame_done
        endif
        move.l 24(a3),a0
        move.l 16(a3),a1
        move.l 28(a3),a2
        bsr hud_composite
        move.l 32(a3),a4
        moveq #2,d7
.pair:
        move.l a4,a0
        move.l 16(a3),a1
        move.l 36(a3),a2
        bsr cockpit_composite
        adda.l #20,a4
        dbra d7,.pair
.frame_done:
        ifd PERF_PROFILE
        move.l d0,-(sp)
        moveq #3,d0
        bsr profile_render_mark
        move.l (sp)+,d0
        endif
        movem.l (sp)+,d2-d7/a2-a6
        rts
        include 'row1x1.s'
        include 'span1x1.s'
        ifd VK2_FILTER
        include 'ground_fast.s'
        endif
        include 'hud_composite.s'
        include 'scaler1x1.s'

        include 'vk2_low.s'

; Materialise a full chunky frame only when results need the frozen background.
        ifd AGA_DIRECT_LOW
materialize_low_frame:
        movem.l d2-d7/a2-a6,-(sp)
        lea scene_low_buffer,a0
        lea chunky,a1
        bsr scene_expand
        lea live_heads,a0
        lea chunky,a1
        lea hud_lut,a2
        bsr hud_composite
        lea live_pairs,a4
        moveq #2,d7
.pair:
        move.l a4,a0
        lea chunky,a1
        lea cockpit_lut,a2
        bsr cockpit_composite
        adda.l #20,a4
        dbra d7,.pair
        movem.l (sp)+,d2-d7/a2-a6
        rts
        endif
