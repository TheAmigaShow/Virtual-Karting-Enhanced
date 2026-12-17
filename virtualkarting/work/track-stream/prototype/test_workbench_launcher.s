; Native test: validate icon with icon.library, run same launcher from CLI
; and via a real non-CLI Process and WBStartup message, wait for the reply.
        section code,code
start:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 4.w,a6
        lea dos_name,a1
        moveq #37,d0
        jsr -552(a6)
        move.l d0,dosbase
        lea icon_name,a1
        moveq #37,d0
        jsr -552(a6)
        move.l d0,a6
        lea launch_name,a0
        jsr -78(a6)
        tst.l d0
        beq fail
        move.l d0,a0
        cmp.b #3,48(a0)
        bne fail
        cmp.w #120,12(a0)
        bne fail
        cmp.w #96,14(a0)
        bne fail
        tst.l 22(a0)
        beq fail
        tst.l 26(a0)
        beq fail
        jsr -90(a6)
        move.l a6,a1
        move.l 4.w,a6
        jsr -414(a6)
        move.l dosbase,a6
        lea launch_name,a0
        move.l a0,d1
        jsr -150(a6)
        move.l d0,segment
        beq fail
        move.l #1,stage
        bsr progress
        move.l segment,d1
        move.l #65536,d2
        lea arguments,a0
        move.l a0,d3
        moveq #1,d4
        jsr -504(a6)
        tst.l d0
        bne fail
        ; Fresh LoadSeg for zero-initialized launcher data on second invocation.
        move.l segment,d1
        jsr -156(a6)
        lea launch_name,a0
        move.l a0,d1
        jsr -150(a6)
        move.l d0,segment
        beq fail
        jsr -600(a6)                   ; GetProgramDir
        move.l d0,d1
        jsr -96(a6)
        move.l d0,wbarg
        beq fail
        move.l 4.w,a6
        jsr -666(a6)                   ; CreateMsgPort
        move.l d0,replyport
        move.l d0,message+14
        beq fail
        move.l dosbase,a6
        lea process_name,a0
        move.l a0,d1
        moveq #0,d2
        move.l segment,d3
        move.l #65536,d4
        jsr -138(a6)                   ; CreateProc: pr_CLI==0
        tst.l d0
        beq fail
        move.l d0,message+20
        move.l segment,message+24
        move.l d0,a2
        move.l #2,stage
        bsr progress
        move.l 4.w,a6
        move.l a2,a0
        lea message,a1
        jsr -366(a6)                   ; PutMsg WBStartup
        move.l replyport,a0
        jsr -384(a6)
        move.l replyport,a0
        jsr -372(a6)
        lea message,a0
        cmp.l a0,d0
        bne fail
        move.l replyport,a0
        jsr -672(a6)                   ; DeleteMsgPort
        move.l dosbase,a6
        move.l wbarg,d1
        jsr -90(a6)
        move.l segment,d1
        jsr -156(a6)
        move.l #3,stage
        bsr progress
        move.l a6,a1
        move.l 4.w,a6
        jsr -414(a6)
        moveq #0,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
fail:
        move.l d0,last_error
        move.l dosbase,a6
        move.l #-1,stage
        bsr progress
        moveq #20,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
progress:
        movem.l d0-d3/a0-a1,-(sp)
        lea report_name,a0
        move.l a0,d1
        move.l #1006,d2
        jsr -30(a6)
        move.l d0,d1
        move.l d0,-(sp)
        lea stage,a0
        move.l a0,d2
        moveq #8,d3
        jsr -48(a6)
        move.l (sp)+,d1
        jsr -36(a6)
        movem.l (sp)+,d0-d3/a0-a1
        rts
dos_name: dc.b 'dos.library',0
icon_name: dc.b 'icon.library',0
process_name: dc.b 'VK Workbench test',0
report_name: dc.b 'PROGDIR:launcher-test.bin',0
arguments: dc.b 10,0
        ifd LAUNCH_RTG
launch_name: dc.b 'PROGDIR:VirtualKarting-RTG',0
arg_name: dc.b 'VirtualKarting-RTG',0
        else
launch_name: dc.b 'PROGDIR:VirtualKarting-AGA',0
arg_name: dc.b 'VirtualKarting-AGA',0
        endif
        even
        section data,data
dosbase: dc.l 0
segment: dc.l 0
replyport: dc.l 0
stage: dc.l 0
last_error: dc.l 0
message: dcb.b 14,0
        dc.l 0
        dc.w 40
        dc.l 0,0,1,0,wbarg
wbarg: dc.l 0,arg_name
