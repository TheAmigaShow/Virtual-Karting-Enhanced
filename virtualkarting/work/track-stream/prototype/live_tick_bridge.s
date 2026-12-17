; Callable original physics+camera adapter; not a standalone executable.
; a0 -> {main base, hunk20+8 address, hunk25 base, held keys ptr, A7 proxy}.
; Caller must bypass original hardware polling at main+$b8a6, and redirect
; hardware accesses before native use. See verification/hardware audit.
; Uses original continuation protocol on private storage, restoring the
; caller's software-stack pointer and normal CPU stack. Non-reentrant.
        section code,code
        dc.l live_tick_step
live_tick_step:
        movem.l d2-d7/a2-a6,-(sp)
        move.l sp,tick_saved_sp
        move.l a0,tick_context
        move.l 4(a0),a1
        move.l (a1),tick_old_soft
        move.l 8(a0),a2
        move.l 12(a0),a3
        move.l (a3),$587(a2)
        clr.b $608(a2)
        lea tick_soft_end-4,a3
        move.l #tick_camera,(a3)
        move.l a3,(a1)
        move.l (a0),a4
        adda.l #$87f2,a4
        move.l 16(a0),sp
        jmp (a4)
tick_camera:
        move.l tick_context,a0
        move.l 4(a0),a1
        lea tick_soft_end-4,a3
        move.l #tick_done,(a3)
        move.l a3,(a1)
        move.l (a0),a4
        adda.l #$8380,a4
        jmp (a4)
tick_done:
        move.l tick_context,a0
        move.l 4(a0),a1
        move.l tick_old_soft,(a1)
        move.l tick_saved_sp,sp
        movem.l (sp)+,d2-d7/a2-a6
        rts
tick_context: dc.l 0
tick_saved_sp: dc.l 0
tick_old_soft: dc.l 0
tick_soft: dcb.b 1024,0
tick_soft_end:
