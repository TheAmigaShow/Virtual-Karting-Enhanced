        section code,code
        dc.b 'V2MP'
        dc.l mip_enabled,mip_notice_frames,mip_buffer
mip_enabled: dc.b 2,0
mip_notice_frames: dc.w 0
mip_texture: dc.l mip_buffer
        include 'mip_select.s'
; Packed runs >=3 are prefixed by 126+length. Literal blocks use length-1.
load_mips:
        ifd RTG_VARIABLE
        bsr sky_cache_load
        endif
        moveq #0,d0
        move.b current_track,d0
        lea mip_sources,a0
        move.l (a0,d0.w*4),a0
        lea mip_buffer,a1
        lea mip_buffer+174080,a2
.block:
        moveq #0,d0
        move.b (a0)+,d0
        bmi .repeat
.literal:
        move.b (a0)+,(a1)+
        dbra d0,.literal
        bra .next
.repeat:
        sub.w #127,d0
        move.b (a0)+,d1
.run:
        move.b d1,(a1)+
        dbra d0,.run
.next:
        cmpa.l a2,a1
        blo .block
        rts
filter_notice:
        ifd AGA_DIRECT_LOW
        clr.l aga_notice
        endif
        tst.w mip_notice_frames
        beq .done
        subq.w #1,mip_notice_frames
        ifd AGA_DIRECT_LOW
        tst.b resolution_active
        beq .chunky
        tst.b engine+$7957
        bne .chunky
        lea aga_notice_off,a0
        tst.b mip_enabled
        beq .remember
        lea aga_notice_on,a0
        cmp.b #2,mip_enabled
        bne .remember
        lea aga_notice_extra,a0
.remember:
        move.l a0,aga_notice
        rts
.chunky:
        endif
        lea notice_off,a0
        tst.b mip_enabled
        beq .draw
        lea notice_strong,a0
        cmp.b #2,mip_enabled
        bne .draw
        lea notice_extra,a0
.draw:
        lea chunky+187*320+96,a1
        moveq #8,d0
.row:
        moveq #31,d1
.copy:
        move.l (a0)+,(a1)+
        dbra d1,.copy
        lea 192(a1),a1
        dbra d0,.row
.done:
        rts
        section mip_work,bss
mip_buffer: ds.b 174080
        section mip_assets,data
notice_off: incbin '../virtualkarting/work/filter-extra/notice-off.bin'
notice_strong: incbin '../virtualkarting/work/filter-extra/notice-on.bin'
notice_extra: incbin '../virtualkarting/work/filter-extra/notice-extra.bin'
mip_sources: dc.l packed0,packed1,packed2,packed3,packed4,packed5
packed0: incbin 'build/track0.rle'
packed1: incbin 'build/track1.rle'
packed2: incbin 'build/track2.rle'
packed3: incbin 'build/track3.rle'
packed4: incbin 'build/track4.rle'
packed5: incbin 'build/track5.rle'
        section code,code
