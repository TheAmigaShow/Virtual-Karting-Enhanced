"""Build AGA-only variants of the shared VK2 renderer. Run after native_gen."""
from pathlib import Path
N=Path('native')
P=Path('../virtualkarting/prototype')
def emit(name,s):
 (N/(name+'.s')).write_text(s)
def sub(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
def read(name,d=N):
 return (d/(name+'.s')).read_text()
aga=read('AGA')
aga=aga[:aga.index('; Flyovers have no full-resolution HUD')]+"        include 'aga_display.s'\n"+aga[aga.index('        ifd NATIVE_PRESENTATION',aga.index('resolution_c2p:')):]
aga=sub(aga,"include 'race_frame1x1.s'","include 'aga_frame.s'")
# One atomic Copper WAIT hides both plane and palette changes.
aga=sub(aga,'set_planes:',"        include 'aga_present.s'\nset_planes:")
aga=sub(aga,'        dc.w $100,$0210,$102,0,$104,0,$106,0',"""        dc.w $100,$0200,$106,0,$180,0,$106,$0200,$180,0,$106,0
copper_gate:
        dc.w $0001,$fffe
        dc.w $100,$0210,$102,0,$104,0,$106,0""")
aga=sub(aga,"""        jsr -270(a6)
        move.l front_buffer(pc),d0
        move.l back_buffer(pc),front_buffer
        move.l d0,back_buffer
        bsr session_apply_aga_palette
        bsr set_planes""","        bsr aga_present")
emit('AGA',aga)
emit('aga_overlay',read('planar_overlay',P).replace('live_heads','heads').replace('live_pairs','pairs'))
frame=read('race_frame1x1').split('; Materialise a full chunky frame')[0]
frame=sub(frame,"include 'vk2_low.s'","include 'aga_low.s'")
frame=sub(frame,'''        ifd AGA_DIRECT_LOW
        tst.b resolution_active
        bne .frame_done''','''        ifd AGA_DIRECT_LOW
        tst.b engine+$7957
        bne .chunky_hud
        tst.b resolution_active
        bne .frame_done
.chunky_hud:''')
# The first sky row has even d6 because the horizon threshold is 98+2*h.
# Rows are drawn bottom to top, before any sprites. Reuse the previous row.
frame=sub(frame,'        bsr live_sky_row','''        ifd VK2_SKY_PAIR
        btst #0,d6
        beq .sample_sky
        lea 320(a4),a0
        move.l a4,a1
        moveq #9,d0
.copy_sky:
        rept 8
        move.l (a0)+,(a1)+
        endr
        dbra d0,.copy_sky
        bra .next
.sample_sky:
        endif
        bsr live_sky_row''')
emit('aga_frame',frame)
low=read('vk2_low')
low=sub(low,'''        ifd AGA_DIRECT_LOW
        rts''','''        ifd AGA_DIRECT_LOW
        ; Last race frame must include its HUD behind the results panel.
        tst.b engine+$7957
        beq .compact
        bra .materialize
.compact:
        rts
.materialize:''')
low=sub(low,'ifd GROUND_FAST','ifd AGA_DIRECT_LOW')
low=sub(low,"include 'span_low.s'","include 'aga_span_low.s'")
emit('aga_low',low)
emit('aga_span_low',read('span_low').replace('ifd GROUND_FAST','ifd VK2_LOW_BFEXT'))
