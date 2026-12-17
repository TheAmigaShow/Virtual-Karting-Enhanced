; Read-only Exec TypeOfMem and CacheControl(mask=0) audit of actual DOS-loaded
; code/buffers. Called at normal exit; never in the rendering loop.
        section code,code
        dc.b 'VKMA'
        dc.l memory_profile_collect,memory_profile_data
memory_profile_write:
        movem.l d0-d3,-(sp)
        bsr memory_profile_collect
        move.l #memory_profile_name,d1
        move.l #memory_profile_data,d2
        move.l #memory_profile_end-memory_profile_data,d3
        bsr profile_write_block
        movem.l (sp)+,d0-d3
        rts
memory_profile_collect:
        movem.l d0-d7/a0-a6,-(sp)
        move.l live_frame_config+8,memory_original_texture+4
        ifd AGA_FIXED_C2P
        move.l c2p_aligned_entry,d0
        beq .static_c2p
        add.l #c2p2x2_fixed_loop-c2p2x2_fixed,d0
        move.l d0,memory_c2p_loop+4
.static_c2p:
        endif
        move.l $4.w,a6
        moveq #0,d0
        moveq #0,d1
        jsr -648(a6)                 ; CacheControl: zero mask changes nothing
        move.l d0,memory_profile_data+12
        lea memory_profile_data+16,a2
        move.l memory_profile_data+8,d7
        subq.l #1,d7
.entry:
        clr.l 12(a2)
        clr.l 16(a2)
        move.l 4(a2),d0
        beq .next
        move.l d0,a1
        jsr -534(a6)                 ; TypeOfMem(start)
        move.l d0,12(a2)
        move.l 4(a2),a1
        adda.l 8(a2),a1
        subq.l #1,a1
        jsr -534(a6)                 ; TypeOfMem(end)
        move.l d0,16(a2)
.next:
        adda.w #20,a2
        dbra d7,.entry
        movem.l (sp)+,d0-d7/a0-a6
        rts
memory_profile_name: dc.b 'PROGDIR:memory-layout.bin',0
        even
; VKMP v1: count, Exec cache flags, then (id,address,size,start_type,end_type).
memory_profile_data: dc.b 'VKMP'
        dc.l 1,(memory_profile_end-memory_profile_data-16)/20,0
        dc.l 1,race_frame1x1,4,0,0
        dc.l 2,vk_span1x1_fast_loop,vk_span1x1_fast_loop_end-vk_span1x1_fast_loop,0,0
        dc.l 3,vk_span_low_loop,vk_span_low_loop_end-vk_span_low_loop,0,0
        dc.l 4,chunky,64000,0,0
        dc.l 5,scene_low_buffer,16000,0,0
memory_original_texture:
        dc.l 6,0,$80000,0,0
        dc.l 7,low_texture,$80000,0,0
        ifd AGA_FIXED_C2P
memory_c2p_loop:
        dc.l 8,c2p2x2_fixed_loop,c2p2x2_fixed_loop_end-c2p2x2_fixed_loop,0,0
        dc.l 9,planar0,64000,0,0
        dc.l 10,planar1,64000,0,0
        endif
memory_profile_end:
