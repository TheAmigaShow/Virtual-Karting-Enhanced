; Fixed converter is position-independent: only internal PC-relative branches.
; Copy once into a Fast-only hunk and align the hot loop, not just its entry.
; Flush instruction caches before execution. No allocations/copies in gameplay.
        section code,code
        dc.b 'VKAC'
        dc.l c2p_aligned_prepare,c2p_aligned_entry,c2p_aligned_storage
        dc.l c2p2x2_fixed,c2p2x2_fixed_end-c2p2x2_fixed
        dc.l c2p2x2_fixed_loop-c2p2x2_fixed
c2p_aligned_prepare:
        movem.l d0-d7/a0-a6,-(sp)
        lea c2p_aligned_storage,a1
        move.l a1,d0
        add.l #c2p2x2_fixed_loop-c2p2x2_fixed+15,d0
        and.l #$fffffff0,d0
        sub.l #c2p2x2_fixed_loop-c2p2x2_fixed,d0
        move.l d0,c2p_aligned_entry
        move.l d0,a1
        lea c2p2x2_fixed,a0
        move.w #(c2p2x2_fixed_end-c2p2x2_fixed)/2-1,d0
.copy:
        move.w (a0)+,(a1)+
        dbra d0,.copy
        move.l $4.w,a6
        jsr -636(a6)                 ; CacheClearU (Exec V37+)
        movem.l (sp)+,d0-d7/a0-a6
        rts
c2p_aligned_entry: dc.l 0
        section aligned_converter,bss,fast
c2p_aligned_storage: ds.b 512
        section code,code
