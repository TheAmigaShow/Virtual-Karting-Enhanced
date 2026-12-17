; Fixed geometry adaptation of Mikael Kalms' public-domain c2p2x2_8_c5_gen.
; Original transpose retained. No modulo setup or speculative next-block read.
; a0=16000 chunky bytes, a1=64000 planar bytes. Preserves d2-d7/a2-a6.
        section code,code
        dc.b 'VKFC'
        dc.l c2p2x2_fixed
c2p2x2_fixed:
        movem.l d2-d7/a2-a6,-(sp)
        lea 24000(a1),a1
        lea 160(a0),a2
        lea 16000(a0),a3
        move.l #$55555555,d4
        move.l #$0f0f0f0f,a4
        move.l #$00ff00ff,a5
        move.l #$33333333,a6
        cnop 0,16
c2p2x2_fixed_loop:
        move.l (a0)+,d0
        move.l (a0)+,d1
        move.l (a0)+,d2
        move.l (a0)+,d3
	move.w	d2,d6			; Swap 16x2
	move.w	d3,d7
	move.w	d0,d2
	move.w	d1,d3
	swap	d2
	swap	d3
	move.w	d2,d0
	move.w	d3,d1
	move.w	d6,d2
	move.w	d7,d3

; a7a6a5a4a3a2a1a0 b7b6b5b4b3b2b1b0 i7i6i5i4i3i2i1i0 j7j6j5j4j3j2j1j0
; e7e6e5e4e3e2e1e0 f7f6f5f4f3f2f1f0 m7m6m5m4m3m2m1m0 n7n6n5n4n3n2n1n0
; c7c6c5c4c3c2c1c0 d7d6d5d4d3d2d1d0 k7k6k5k4k3k2k1k0 l7l6l5l4l3l2l1l0
; g7g6g5g4g3g2g1g0 h7h6h5h4h3h2h1h0 o7o6o5o4o3o2o1o0 p7p6p5p4p3p2p1p0

	move.l	a4,d5		; Swap 4x2
	move.l	d2,d6
	move.l	d3,d7
	lsr.l	#4,d6
	lsr.l	#4,d7
	eor.l	d0,d6
	eor.l	d1,d7
	and.l	d5,d6
	and.l	d5,d7
	eor.l	d6,d0
	eor.l	d7,d1
	lsl.l	#4,d6
	lsl.l	#4,d7
	eor.l	d6,d2
	eor.l	d7,d3

; a7a6a5a4c7c6c5c4 b7b6b5b4d7d6d5d4 i7i6i5i4k7k6k5k4 j7j6j5j4l7l6l5l4
; e7e6e5e4g7g6g5g4 f7f6f5f4h7h6h5h4 m7m6m5m4o7o6o5o4 n7n6n5n4p7p6p5p4
; a3a2a1a0c3c2c1c0 b3b2b1b0d3d2d1d0 i3i2i1i0k3k2k1k0 j3j2j1j0l3l2l1l0
; e3e2e1e0g3g2g1g0 f3f2f1f0h3h2h1h0 m3m2m1m0o3o2o1o0 n3n2n1n0p3p2p1p0

	move.l	a5,d5		; Swap 8x1
	move.l	d1,d6
	move.l	d3,d7
	lsr.l	#8,d6
	lsr.l	#8,d7
	eor.l	d0,d6
	eor.l	d2,d7
	and.l	d5,d6
	and.l	d5,d7
	eor.l	d6,d0
	eor.l	d7,d2
	lsl.l	#8,d6
	lsl.l	#8,d7
	eor.l	d6,d1
	eor.l	d7,d3

; a7a6a5a4c7c6c5c4 e7e6e5e4g7g6g5g4 i7i6i5i4k7k6k5k4 m7m6m5m4o7o6o5o4
; b7b6b5b4d7d6d5d4 f7f6f5f4h7h6h5h4 j7j6j5j4l7l6l5l4 n7n6n5n4p7p6p5p4
; a3a2a1a0c3c2c1c0 e3e2e1e0g3g2g1g0 i3i2i1i0k3k2k1k0 m3m2m1m0o3o2o1o0
; b3b2b1b0d3d2d1d0 f3f2f1f0h3h2h1h0 j3j2j1j0l3l2l1l0 n3n2n1n0p3p2p1p0

	move.l	a6,d5		; Swap 2x2
	move.l	d1,d6
	move.l	d3,d7
	lsr.l	#2,d6
	lsr.l	#2,d7
	eor.l	d0,d6
	eor.l	d2,d7
	and.l	d5,d6
	and.l	d5,d7
	eor.l	d6,d0
	eor.l	d7,d2
	lsl.l	#2,d6
	lsl.l	#2,d7
	eor.l	d6,d1
	eor.l	d7,d3

; a7a6b7b6c7c6d7d6 e7e6f7f6g7g6h7h6 i7i6j7j6k7k6l7l6 m7m6n7n6o7o6p7p6
; a5a4b5b4c5c4d5d4 e5e4f5f4g5g4h5h4 i5i4j5j4k5k4l5l4 m5m4n5n4o5o4p5p4
; a3a2b3b2c3c2d3d2 e3e2f3f2g3g2h3h2 i3i2j3j2k3k2l3l2 m3m2n3n2o3o2p3p2
; a1a0b1b0c1c0d1d0 e1e0f1f0g1g0h1h0 i1i0j1j0k1k0l1l0 m1m0n1n0o1o0p1p0

        move.l d0,d6
        lsr.l #1,d6
        eor.l d0,d6
        and.l d4,d6
        eor.l d6,d0
        move.l d0,32000(a1)
        move.l d0,32040(a1)
        eor.l d6,d0
        add.l d6,d6
        eor.l d0,d6
        move.l d6,24000(a1)
        move.l d6,24040(a1)
        move.l d1,d6
        lsr.l #1,d6
        eor.l d1,d6
        and.l d4,d6
        eor.l d6,d1
        move.l d1,16000(a1)
        move.l d1,16040(a1)
        eor.l d6,d1
        add.l d6,d6
        eor.l d1,d6
        move.l d6,8000(a1)
        move.l d6,8040(a1)
        move.l d2,d6
        lsr.l #1,d6
        eor.l d2,d6
        and.l d4,d6
        eor.l d6,d2
        move.l d2,0(a1)
        move.l d2,40(a1)
        eor.l d6,d2
        add.l d6,d6
        eor.l d2,d6
        move.l d6,-8000(a1)
        move.l d6,-7960(a1)
        move.l d3,d6
        lsr.l #1,d6
        eor.l d3,d6
        and.l d4,d6
        eor.l d6,d3
        move.l d3,-16000(a1)
        move.l d3,-15960(a1)
        eor.l d6,d3
        add.l d6,d6
        eor.l d3,d6
        move.l d6,-24000(a1)
        move.l d6,-23960(a1)
        addq.l #4,a1
        cmpa.l a2,a0
        blo c2p2x2_fixed_loop
c2p2x2_fixed_loop_end:
        adda.w #40,a1
        adda.w #160,a2
        cmpa.l a3,a0
        blo c2p2x2_fixed_loop
        movem.l (sp)+,d2-d7/a2-a6
        rts
c2p2x2_fixed_end:
