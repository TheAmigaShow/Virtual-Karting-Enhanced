; Optional timer.device microsecond stage totals. No disk writes in the loop.
; Two banks (1x1,2x2): frame count, rendering, audio/palette, C2P/upload, wait.
        section code,code
profile_begin:
        movem.l d0-d7/a0-a6,-(sp)
        clr.b profile_active
        tst.b clock_enabled
        beq .done
        cmp.l #3,session_phase
        bne .done
        tst.b flyover_active
        bne .done
        moveq #0,d0
        move.b resolution_requested,d0
        mulu.w #20,d0
        lea profile_data+8,a0
        adda.l d0,a0
        move.l a0,profile_bank
        st profile_active
        bsr profile_now
        move.l d0,profile_last
        move.l d0,profile_render_last
        moveq #0,d0
        move.b resolution_requested,d0
        mulu.w #24,d0
        lea profile_render_data+8,a0
        adda.l d0,a0
        move.l a0,profile_render_bank
        moveq #0,d0
        move.b resolution_requested,d0
        mulu.w #12,d0
        lea profile_display_data+8,a0
        adda.l d0,a0
        move.l a0,profile_display_bank
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
profile_mark:
        movem.l d0-d7/a0-a6,-(sp)
        tst.b profile_active
        beq .done
        move.l d0,d7
        bsr profile_now
        move.l d0,d1
        sub.l profile_last,d1
        move.l d0,profile_last
        cmp.l #1,d7
        bne .not_display_start
        move.l d0,profile_display_last
.not_display_start:
        move.l profile_bank,a0
        add.l d1,4(a0,d7.l*4)
        cmp.l #3,d7
        bne .done
        addq.l #1,(a0)
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
profile_now:
        move.l clock_base,a6
        lea profile_time,a0
        jsr -66(a6)
        move.l profile_time,d0
        mulu.l #1000000,d0
        add.l profile_time+4,d0
        rts
profile_render_mark:
        movem.l d0-d7/a0-a6,-(sp)
        tst.b profile_active
        beq .done
        move.l d0,d7
        bsr profile_now
        move.l d0,d1
        sub.l profile_render_last,d1
        move.l d0,profile_render_last
        move.l profile_render_bank,a0
        add.l d1,4(a0,d7.l*4)
        cmp.l #4,d7
        bne .done
        addq.l #1,(a0)
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
; Display costs: conversion/upload then planar overlay. The outer stage
; still includes both, preserving the existing performance.bin format.
profile_display_mark:
        movem.l d0-d7/a0-a6,-(sp)
        tst.b profile_active
        beq .done
        move.l d0,d7
        bsr profile_now
        move.l d0,d1
        sub.l profile_display_last,d1
        move.l d0,profile_display_last
        move.l profile_display_bank,a0
        add.l d1,4(a0,d7.l*4)
        tst.l d7
        beq .done
        addq.l #1,(a0)
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
; No planar overlay on 1x1 or RTG: finish count without timing a dummy pass.
profile_display_no_overlay:
        movem.l a0,-(sp)
        tst.b profile_active
        beq .done
        move.l profile_display_bank,a0
        addq.l #1,(a0)
.done:
        movem.l (sp)+,a0
        rts
profile_write:
        movem.l d0-d3,-(sp)
        move.l #profile_name,d1
        move.l #profile_data,d2
        moveq #48,d3
        bsr profile_write_block
        move.l #profile_render_name,d1
        move.l #profile_render_data,d2
        moveq #56,d3
        bsr profile_write_block
        move.l #profile_display_name,d1
        move.l #profile_display_data,d2
        moveq #32,d3
        bsr profile_write_block
        ifd SCENE_PROFILE
        move.l #scene_profile_name,d1
        move.l #scene_profile_data,d2
        move.l #136,d3
        bsr profile_write_block
        move.l #scene_division_name,d1
        move.l #scene_division_data,d2
        move.l #112,d3
        bsr profile_write_block
        endif
        movem.l (sp)+,d0-d3
        rts
profile_write_block:
        movem.l d0-d7/a0-a6,-(sp)
        move.l d2,a2
        move.l d3,d6
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .done
        move.l d0,d7
        move.l d0,d1
        move.l a2,d2
        move.l d6,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
profile_render_name: dc.b 'PROGDIR:render-costs.bin',0
        even
profile_render_data: dc.b 'VKPR'
        dc.l 1
        dcb.l 12,0
profile_render_bank: dc.l 0
profile_render_last: dc.l 0
profile_name: dc.b 'PROGDIR:performance.bin',0
        even
profile_data: dc.b 'VKPF'
        dc.l 1
        dcb.l 10,0
profile_bank: dc.l 0
profile_last: dc.l 0
profile_time: dc.l 0,0
profile_active: dc.b 0
        even

profile_display_name: dc.b 'PROGDIR:display-costs.bin',0
        even
profile_display_data: dc.b 'VKPC'
        dc.l 1
        dcb.l 6,0
profile_display_bank: dc.l 0
profile_display_last: dc.l 0

        ifd SCENE_PROFILE
        include 'scene_profile.s'
        endif
