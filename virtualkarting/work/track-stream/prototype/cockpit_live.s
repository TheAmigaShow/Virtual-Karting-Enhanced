; Frame adapter for the original hunk-24 cockpit Copper fields.
; a0=hunk24 base, a1=top-down 320x200 remapped frame, a2=16-byte LUT.
; Refreshes all three attached pairs every call; skips hidden pairs.
        section code,code
        dc.l cockpit_live,cockpit_frame_hook,hook_config
cockpit_live:
        movem.l d2-d7/a2-a6,-(sp)
        lea -20(sp),sp
        move.l a0,a3
        move.l a1,a4
        move.l a2,a5
        moveq #0,d7
.pair:
        move.l d7,d0
        lsr.l #1,d0
        lea $614(a3,d0.w),a6
        moveq #0,d2
        move.w 2(a6),d2
        moveq #0,d3
        move.w $1a(a6),d3
        move.l d2,d0
        lsr.w #8,d0
        btst #2,d3
        beq .ystart
        add.w #256,d0
.ystart:
        tst.w d0
        beq .next
        move.l d3,d1
        lsr.w #8,d1
        btst #1,d3
        beq .yend
        add.w #256,d1
.yend:
        sub.l d0,d1
        ble .next
        move.l d1,16(sp)
        sub.l #65,d0
        move.l d0,12(sp)
        and.l #255,d2
        add.l d2,d2
        and.l #1,d3
        add.l d3,d2
        sub.l #128,d2
        move.l d2,8(sp)
        lea $67c(a3,d7.w),a6
        moveq #0,d0
        move.w 2(a6),d0
        swap d0
        move.w 6(a6),d0
        move.l d0,(sp)
        moveq #0,d0
        move.w 10(a6),d0
        swap d0
        move.w 14(a6),d0
        move.l d0,4(sp)
        move.l sp,a0
        move.l a4,a1
        move.l a5,a2
        bsr cockpit_composite
.next:
        add.l #16,d7
        cmp.l #48,d7
        blt .pair
        lea 20(sp),sp
        movem.l (sp)+,d2-d7/a2-a6
        rts
; Replaces hunk0+$f186 software return after original overlay selection.
; Install only with config set and a fresh remapped frame already prepared.
; Original A7 can point at custom registers. Non-reentrant frame hook.
cockpit_frame_hook:
        move.l sp,hook_saved_sp
        lea hook_stack_end,sp
        movem.l d0-d7/a0-a6,-(sp)
        move.l hook_config,a0
        move.l hook_config+4,a1
        move.l hook_config+8,a2
        bsr cockpit_live
        movem.l (sp)+,d0-d7/a0-a6
        move.l hook_saved_sp,sp
        move.l hook_config+12,a4
        move.l (a4),a4
        move.l (a4)+,a5
        move.l a4,([hook_config+12])
        jmp (a5)
hook_config: dc.l 0,0,0,0 ; copper base, frame, LUT, hunk20+8 address
hook_saved_sp: dc.l 0
hook_stack: dcb.b 2048,0
hook_stack_end:
        include "cockpit_composite.s"
