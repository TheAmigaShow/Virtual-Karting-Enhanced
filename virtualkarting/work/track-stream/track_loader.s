        include 'work/track-stream/metadata.i'
; Load one track/class into existing engine storage and one mip buffer.
; No allocation or file handle survives this call. No I/O during rendering.
        section code,code
track_resource_load:
        movem.l d2-d7/a2-a6,-(sp)
        move.l #-1,track_load_status
        move.l #-1,track_loaded
        clr.l track_ready
        clr.l track_file
        clr.l track_dosbase
        move.l session_track,d0
        cmp.l #2,d0
        bhi .done
        move.l session_class,d1
        cmp.l #1,d1
        bhi .done
        add.l d0,d0
        addq.l #1,d0
        sub.l d1,d0             ; original resource order: track*2 + 1-class
        mulu.l #48,d0
        lea track_expected_entries,a5
        adda.l d0,a5
        add.l #16,d0
        move.l d0,track_entry_offset
        move.l 4.w,a6
        lea track_dosname,a1
        moveq #0,d0
        jsr -552(a6)
        move.l d0,track_dosbase
        beq .done
        move.l d0,a6
        move.l #track_filename,d1
        move.l #1005,d2
        jsr -30(a6)
        move.l d0,track_file
        beq .close_library
        ; Check actual length, then rewind and verify the versioned header.
        move.l d0,d1
        moveq #0,d2
        moveq #1,d3
        jsr -66(a6)
        cmp.l #-1,d0
        beq .close_file
        move.l track_file,d1
        moveq #0,d2
        moveq #-1,d3
        jsr -66(a6)
        cmp.l #TRACK_FILE_BYTES,d0
        bne .close_file
        move.l track_file,d1
        move.l #track_header,d2
        moveq #16,d3
        jsr -42(a6)
        cmp.l #16,d0
        bne .close_file
        lea track_header,a0
        lea track_expected_header,a1
        moveq #3,d0
.header:
        cmpm.l (a0)+,(a1)+
        bne .close_file
        dbra d0,.header
        move.l track_file,d1
        move.l track_entry_offset,d2
        moveq #-1,d3
        jsr -66(a6)
        cmp.l #-1,d0
        beq .close_file
        move.l track_file,d1
        move.l #track_entry,d2
        moveq #48,d3
        jsr -42(a6)
        cmp.l #48,d0
        bne .close_file
        lea track_entry,a0
        move.l a5,a1
        moveq #11,d0
.entry:
        cmpm.l (a0)+,(a1)+
        bne .close_file
        dbra d0,.entry
        ; Metadata must match this build before any original-state write.
        lea track_destinations,a4
        moveq #3,d7
.block:
        move.l track_file,d1
        move.l (a5),d2
        moveq #-1,d3
        jsr -66(a6)
        cmp.l #-1,d0
        beq .close_file
        move.l track_file,d1
        move.l (a4),d2
        move.l 4(a5),d3
        jsr -42(a6)
        cmp.l 4(a5),d0
        bne .close_file
        move.l (a4)+,a0
        move.l d0,d1
        bsr track_checksum
        cmp.l 8(a5),d0
        bne .close_file
        lea 12(a5),a5
        dbra d7,.block
        clr.l track_load_status
.close_file:
        move.l track_file,d1
        jsr -36(a6)
        tst.l d0
        bne .closed
        move.l #-1,track_load_status
.closed:
        clr.l track_file
.close_library:
        move.l track_dosbase,a1
        move.l 4.w,a6
        jsr -414(a6)
        clr.l track_dosbase
.done:
        move.l track_load_status,d0
        movem.l (sp)+,d2-d7/a2-a6
        tst.l d0
        rts
; Rotate/XOR complete BE longwords, then remaining bytes; d1 length, a0 source.
track_checksum:
        moveq #0,d0
        move.l d1,d2
        lsr.l #2,d2
        beq .tail
.loop:
        rol.l #1,d0
        move.l (a0)+,d3
        eor.l d3,d0
        subq.l #1,d2
        bne .loop
.tail:
        and.l #3,d1
        beq .done
.bytes:
        rol.l #1,d0
        moveq #0,d3
        move.b (a0)+,d3
        eor.l d3,d0
        subq.l #1,d1
        bne .bytes
.done:
        rts
track_error_draw:
        tst.l track_load_status
        beq .done
        tst.l session_phase
        bne .done
        movem.l d0-d3/a0,-(sp)
        lea chunky+166*320+12,a0
        moveq #23,d2
        move.l #TRACK_MENU_BLACK,d3
.row:
        move.w #295,d1
.col:
        move.b d3,(a0)+
        dbra d1,.col
        lea 24(a0),a0
        dbra d2,.row
        lea track_error_line1,a0
        move.l #170*320+20,d0
        bsr session_text
        lea track_error_line2,a0
        move.l #181*320+20,d0
        bsr session_text
        movem.l (sp)+,d0-d3/a0
.done:
        rts
        section track_data,data
track_filename: dc.b 'PROGDIR:VK-Tracks.dat',0
track_dosname: dc.b 'dos.library',0
track_error_line1: dc.b 'TRACK DATA MISSING OR INVALID',0
track_error_line2: dc.b 'KEEP VK-TRACKS.DAT BESIDE THE GAME',0
        even
track_destinations: dc.l snapshot_h7,mip_buffer,snapshot_h8,snapshot_h18+16
        dc.b 'VKTL'
        dc.l track_resource_load,track_load_status,track_ready,track_loaded
        dc.l mip_buffer,snapshot_h7,snapshot_h8,snapshot_h18+16
        dc.l track_error_draw,track_expected_header,track_expected_entries
        section track_state,bss
track_file: ds.l 1
track_dosbase: ds.l 1
track_entry_offset: ds.l 1
track_header: ds.b 16
track_entry: ds.b 48
track_load_status: ds.l 1
track_ready: ds.l 1
track_loaded: ds.l 1
        section code,code
