; 160x100 scene sampling. HUD/cockpit remain in the full-resolution pass.
        section code,code
        dc.b 'VKLO'
        dc.l resolution_requested,resolution_active,scene_low_buffer,scene_low,scene_expand
scene_low:
        tst.b live_affine_mode
        beq .perspective
        bsr affine_low
        bra .objects
.perspective:
        move.l 8(a3),a0
        bsr low_texture_prepare
        lea scene_low_buffer+15840,a4
        moveq #0,d6
.row:
        move.l d6,d0
        sub.l #98,d0
        move.l (a3),a0
        move.l (a0),d1
        add.l d1,d1
        cmp.l d1,d0
        bge .sky
        movem.l d6-d7/a3,-(sp)
        move.l 4(a3),a1
        bsr vk_row_low
        move.l a4,a0
        lea low_texture,a1
        bsr vk_span_low
        movem.l (sp)+,d6-d7/a3
        bra .next
.sky:
        ifd SCENE_PROFILE
        tst.b scene_profile_sky_started
        bne .sky_profile_ready
        bsr scene_profile_sky
.sky_profile_ready:
        endif
        tst.b live_sky_mode
        beq .legacy
        bsr live_sky_row_low
        bra .next
.legacy:
        move.l d6,d0
        lsr.l #1,d0
        lsl.l #8,d0
        add.l #48,d0
        move.l 12(a3),a0
        adda.l d0,a0
        move.l a4,a1
        move.w #159,d1
        moveq #0,d0
.sky_pixel:
        move.b (a0)+,d0
        move.b (a5,d0.w),(a1)+
        dbra d1,.sky_pixel
.next:
        suba.l #160,a4
        addq.l #2,d6
        cmp.l #200,d6
        blt .row
.objects:
        ifd SCENE_PROFILE
        bsr scene_profile_objects
        endif
        move.l 40(a3),d7
        beq .expand
        move.l 44(a3),a4
        subq.l #1,d7
.object:
        move.l (a4),a0
        lea scene_low_buffer,a1
        move.l a5,a2
        bsr scale_low_topdown_mapped
        addq.l #8,a4
        dbra d7,.object
.expand:
        ifd SCENE_PROFILE
        bsr scene_profile_end
        endif
        ifd PERF_PROFILE
        move.l d0,-(sp)
        moveq #1,d0
        bsr profile_render_mark
        move.l (sp)+,d0
        endif
        ifd AGA_DIRECT_LOW
        ; Last race frame must include its HUD behind the results panel.
        tst.b engine+$7957
        beq .compact
        bra .materialize
.compact:
        rts
.materialize:
        endif
        lea scene_low_buffer,a0
        move.l 16(a3),a1
scene_expand:
        movem.l d3/a2,-(sp)
        lea scene_double_words,a2
        moveq #0,d0
        move.w #99,d2
.row:
        move.w #19,d1
.group:
        move.b (a0)+,d0
        move.w (a2,d0.w*2),d3
        swap d3
        move.b (a0)+,d0
        move.w (a2,d0.w*2),d3
        move.l d3,0(a1)
        move.l d3,320(a1)
        move.b (a0)+,d0
        move.w (a2,d0.w*2),d3
        swap d3
        move.b (a0)+,d0
        move.w (a2,d0.w*2),d3
        move.l d3,4(a1)
        move.l d3,324(a1)
        move.b (a0)+,d0
        move.w (a2,d0.w*2),d3
        swap d3
        move.b (a0)+,d0
        move.w (a2,d0.w*2),d3
        move.l d3,8(a1)
        move.l d3,328(a1)
        move.b (a0)+,d0
        move.w (a2,d0.w*2),d3
        swap d3
        move.b (a0)+,d0
        move.w (a2,d0.w*2),d3
        move.l d3,12(a1)
        move.l d3,332(a1)
        adda.w #16,a1
        dbra d1,.group
        adda.w #320,a1
        dbra d2,.row
        movem.l (sp)+,d3/a2
        rts
scene_double_words:
        dc.w 0,257,514,771,1028,1285,1542,1799,2056,2313,2570,2827,3084,3341,3598,3855
        dc.w 4112,4369,4626,4883,5140,5397,5654,5911,6168,6425,6682,6939,7196,7453,7710,7967
        dc.w 8224,8481,8738,8995,9252,9509,9766,10023,10280,10537,10794,11051,11308,11565,11822,12079
        dc.w 12336,12593,12850,13107,13364,13621,13878,14135,14392,14649,14906,15163,15420,15677,15934,16191
        dc.w 16448,16705,16962,17219,17476,17733,17990,18247,18504,18761,19018,19275,19532,19789,20046,20303
        dc.w 20560,20817,21074,21331,21588,21845,22102,22359,22616,22873,23130,23387,23644,23901,24158,24415
        dc.w 24672,24929,25186,25443,25700,25957,26214,26471,26728,26985,27242,27499,27756,28013,28270,28527
        dc.w 28784,29041,29298,29555,29812,30069,30326,30583,30840,31097,31354,31611,31868,32125,32382,32639
        dc.w 32896,33153,33410,33667,33924,34181,34438,34695,34952,35209,35466,35723,35980,36237,36494,36751
        dc.w 37008,37265,37522,37779,38036,38293,38550,38807,39064,39321,39578,39835,40092,40349,40606,40863
        dc.w 41120,41377,41634,41891,42148,42405,42662,42919,43176,43433,43690,43947,44204,44461,44718,44975
        dc.w 45232,45489,45746,46003,46260,46517,46774,47031,47288,47545,47802,48059,48316,48573,48830,49087
        dc.w 49344,49601,49858,50115,50372,50629,50886,51143,51400,51657,51914,52171,52428,52685,52942,53199
        dc.w 53456,53713,53970,54227,54484,54741,54998,55255,55512,55769,56026,56283,56540,56797,57054,57311
        dc.w 57568,57825,58082,58339,58596,58853,59110,59367,59624,59881,60138,60395,60652,60909,61166,61423
        dc.w 61680,61937,62194,62451,62708,62965,63222,63479,63736,63993,64250,64507,64764,65021,65278,65535

; Original affine samples, compact output and original clipped rectangle.
affine_low:
        movem.l d2-d7/a2-a6,-(sp)
        lea live_affine_config,a6
        lea scene_low_buffer,a0
        move.l 32(a6),a5
        moveq #0,d1
        move.b (a5),d1
        move.w #15999,d0
.clear:
        move.b d1,(a0)+
        dbra d0,.clear
        move.l 40(a6),d0
        mulu.w #160,d0
        add.l 36(a6),d0
        lea scene_low_buffer,a0
        adda.l d0,a0
        moveq #0,d0
.row:
        movem.l d0/a0,-(sp)
        move.l 16(a6),d3
        muls.l d0,d3
        add.l (a6),d3
        move.l 20(a6),d4
        muls.l d0,d4
        add.l 4(a6),d4
        swap d3
        ext.l d3
        move.l d3,a2
        and.l #$7fe00,d4
        move.l d4,a3
        move.l 24(a6),a1
        move.l 8(a6),d7
        move.l 12(a6),d6
        moveq #0,d4
        moveq #0,d5
        move.l 44(a6),d0
        subq.l #1,d0
.pixel:
        add.l d7,d4
        add.l d6,d5
        move.l d4,d2
        move.l d5,d3
        swap d2
        ext.l d2
        and.l #$fffffe00,d3
        add.l d3,d2
        add.l a2,d2
        add.l a3,d2
        and.l #$7ffff,d2
        moveq #0,d1
        move.b (a1,d2.l),d1
        move.b (a5,d1.w),(a0)+
        dbra d0,.pixel
        movem.l (sp)+,d0/a0
        adda.w #160,a0
        addq.l #1,d0
        cmp.l 48(a6),d0
        blt .row
        movem.l (sp)+,d2-d7/a2-a6
        rts
        include 'low_texture.s'
        include 'aga_span_low.s' 
        include 'sky_low.s'
        section resolution_state,bss
resolution_requested: ds.b 1
resolution_active: ds.b 1
        ; DOS hunk bases are longword-aligned. Avoid split longword reads
        ; from the compact scene in the AGA converter.
        ifd AGA_DIRECT_LOW
        cnop 0,4
        else
        even
        endif
scene_low_buffer: ds.b 16000
        section code,code
