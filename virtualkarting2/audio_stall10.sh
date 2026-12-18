set -e
v=../virtualkarting
# Insert four refresh waits before paint only while race audio is active.
sed '/^        bsr paint$/i\        bsr pause_paint' native/bridge.s >build/stallbridge.s
for mode in AGA RTG; do
 sed '/bsr settings_save/a\        bsr save_probe' native/$mode.s >build/measure$mode.s
 sed "s@include 'bridge.s'@include 'build/stallbridge.s'@" -i build/measure$mode.s
 if [ "$mode" = AGA ]; then sed -i "/^\.frames:$/a\        move.l a6,testgfx" build/measure$mode.s; fi
 cat >>build/measure$mode.s <<'ASM'
        section code,code
save_probe:
        movem.l d0-d7/a0-a6,-(sp)
        move.l #probe_file,d1
        move.l #1006,d2
        jsr -30(a6)
        move.l d0,d7
        beq .done
        move.l d7,d1
        move.l #sfx_wakes,d2
        moveq #20,d3
        jsr -48(a6)
        move.l d7,d1
        move.l #audio_status,d2
        moveq #12,d3
        jsr -48(a6)
        move.l d7,d1
        move.l #test_frames,d2
        moveq #12,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
testgfx: dc.l 0
test_frames: dc.l 0
test_intervals: dc.l 0
test_writes: dc.l 0
pause_paint:
        tst.b sfx_active
        beq .return
        movem.l d0-d7/a0-a6,-(sp)
        ifd RTG_VARIABLE
        move.l gfxbase,a6
        else
        move.l testgfx,a6
        endif
        addq.l #1,test_frames
        move.l sfx_played,d3
        move.l audio_updates,d4
        moveq #3,d2
.block:
        jsr -270(a6)
        dbra d2,.block
        sub.l sfx_played,d3
        sub.l audio_updates,d4
        sub.l d3,test_intervals
        sub.l d4,test_writes
        movem.l (sp)+,d0-d7/a0-a6
.return:
        rts
probe_file: dc.b 'PROGDIR:stats.bin',0
        even
ASM
 flags=""
 if [ "$mode" = AGA ]; then flags="-DAGA_DIRECT_LOW=1 -DVK2_SKY_PAIR=1 -DVK2_LOW_BFEXT=1"; fi
 $v/toolchain/vasm/vasmm68k_mot -quiet $flags -DSTARTUP_FLYOVER=1 -m68030 -Fhunkexe -kick1hunks -Inative -I$v/prototype/include -I$v/prototype -I$v/vendor/kalms-c2p -o build/Stall$mode build/measure$mode.s
done
