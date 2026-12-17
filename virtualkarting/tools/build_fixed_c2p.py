"""Fixed 160x100 -> 320x200 eight-plane variant of Kalms' public-domain shuffle."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
v=(R/'vendor/kalms-c2p/normal/c2p2x2_8_c5_gen.s').read_text()
a=v.index('\tmove.w\td2,d6');b=v.index('\tmove.l\td0,d6',a)
shuffle=v[a:b]
for mask,reg in [('0f0f0f0f','a4'),('00ff00ff','a5'),('33333333','a6')]:
 shuffle=shuffle.replace('#$'+mask+',d5',reg+',d5')
# Preserve the exact Kalms transpose, without the generic pipelined addressing.
s='''; Fixed geometry adaptation of Mikael Kalms' public-domain c2p2x2_8_c5_gen.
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
'''+shuffle
for reg,plane in [(0,7),(1,5),(2,3),(3,1)]:
 high=(plane-3)*8000;low=(plane-4)*8000
 s+=f'''        move.l d{reg},d6
        lsr.l #1,d6
        eor.l d{reg},d6
        and.l d4,d6
        eor.l d6,d{reg}
        move.l d{reg},{high}(a1)
        move.l d{reg},{high+40}(a1)
        eor.l d6,d{reg}
        add.l d6,d6
        eor.l d{reg},d6
        move.l d6,{low}(a1)
        move.l d6,{low+40}(a1)
'''
s+='''        addq.l #4,a1
        cmpa.l a2,a0
        blo c2p2x2_fixed_loop
c2p2x2_fixed_loop_end:
        adda.w #40,a1
        adda.w #160,a2
        cmpa.l a3,a0
        blo c2p2x2_fixed_loop
        movem.l (sp)+,d2-d7/a2-a6
        rts
'''
s+='c2p2x2_fixed_end:\n'
(R/'prototype/c2p2x2_fixed.s').write_text(s)
