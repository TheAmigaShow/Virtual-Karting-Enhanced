; Workbench/CLI shell for the unchanged, independently verified game binary.
; Keep the launcher and target in the same drawer. No WHDLoad dependency.
        section code,code
start:
        movem.l d2-d7/a2-a6,-(sp)
        moveq #20,d7
        move.l 4.w,a6
        suba.l a1,a1
        jsr -294(a6)                   ; FindTask(NULL)
        move.l d0,a2
        tst.l 172(a2)                  ; pr_CLI
        bne .open
        lea 92(a2),a0                  ; pr_MsgPort
        jsr -384(a6)                   ; WaitPort
        lea 92(a2),a0
        jsr -372(a6)                   ; GetMsg: retain until all work ends
        move.l d0,startup_message
.open:
        lea dos_name(pc),a1
        moveq #37,d0
        jsr -552(a6)                   ; OpenLibrary
        move.l d0,a5
        tst.l d0
        beq .reply
        move.l a5,a6
        move.l startup_message,d0
        beq .load
        move.l d0,a0
        tst.l 28(a0)                   ; sm_NumArgs
        beq .close
        move.l 36(a0),a0               ; sm_ArgList[0].wa_Lock
        move.l (a0),d1
        jsr -96(a6)                    ; DupLock: own our PROGDIR lock
        tst.l d0
        beq .close
        move.l d0,d1
        jsr -594(a6)                   ; SetProgramDir
        move.l d0,previous_directory
        st directory_changed
.load:
        lea game_name(pc),a0
        move.l a0,d1
        jsr -150(a6)                   ; LoadSeg
        move.l d0,d6
        beq .close
        move.l d6,d1
        move.l #65536,d2               ; explicit game stack, independent of icon
        lea arguments(pc),a0
        move.l a0,d3
        moveq #1,d4
        jsr -504(a6)                   ; RunCommand (synchronous)
        move.l d0,d7
        move.l d6,d1
        jsr -156(a6)                   ; UnLoadSeg after game cleanup
.close:
        tst.b directory_changed
        beq .close_library
        move.l previous_directory,d1
        jsr -594(a6)
        move.l d0,d1
        jsr -90(a6)                    ; UnLock only our duplicate
.close_library:
        move.l a5,a1
        move.l 4.w,a6
        jsr -414(a6)
.reply:
        move.l startup_message,d0
        beq .return
        ; Standard Workbench exit handshake: forbid before replying so WB
        ; cannot unload this launcher while its final instructions execute.
        move.l 4.w,a6
        jsr -132(a6)
        move.l startup_message,a1
        jsr -378(a6)
.return:
        move.l d7,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
arguments: dc.b 10,0
dos_name: dc.b 'dos.library',0
        ifd LAUNCH_RTG
game_name: dc.b 'PROGDIR:VK-Intro-RTG',0
        else
game_name: dc.b 'PROGDIR:VK-Intro-AGA',0
        endif
        even
        section data,data
startup_message: dc.l 0
previous_directory: dc.l 0
directory_changed: dc.b 0
        even
