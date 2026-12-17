"""Generate paired fast compositors; retain original edge/generic-palette fallback."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for kind,filename,label,width in [('hud','hud_sprite2.s','hud_sprite2',4),('kart','cockpit_composite.s','cockpit_composite',2)]:
 old=(R/'work/composite-baseline'/filename).read_text().replace(label+':',label+'_slow:')
 # Keep the exported old entry table pointing to the public fast wrapper.
 s=f'''        section code,code
{label}:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 8(a0),d0
        bmi .fallback
        cmp.l #256,d0
        bgt .fallback
'''
 if kind=='hud':
  s+='''        move.l a2,d0
        sub.l #hud_lut,d0
        cmp.l #112,d0
        bhi .fallback
        move.l d0,d1
        and.l #15,d1
        bne .fallback
        lsl.l #7,d0
        lea chunky_hud_groups,a2
        adda.l d0,a2
'''
 else:
  s+='''        cmpa.l #cockpit_lut,a2
        bne .fallback
        lea chunky_kart_groups,a2
'''
 s+='''        move.l 16(a0),d7
        ble .return
        cmp.l #512,d7
        bgt .return
        move.l 12(a0),d6
        cmp.l #200,d6
        bge .return
        add.l d6,d7
        ble .return
        cmp.l #200,d7
        ble .bottom
        move.l #200,d7
.bottom:
        moveq #0,d5
        tst.l d6
        bpl .top
        move.l d6,d5
        neg.l d5
        lsl.l #4,d5
        moveq #0,d6
.top:
        sub.l d6,d7
        subq.l #1,d7
        mulu.w #320,d6
        add.l 8(a0),d6
        lea (a1,d6.l),a3
'''
 if kind=='kart':s+='        move.l 4(a0),a1\n        adda.l d5,a1\n'
 s+='''        move.l (a0),a0
        adda.l d5,a0
.row:
        rept 2
        move.l (a0)+,d0
        move.l 4(a0),d1
'''
 if kind=='kart':s+='        move.l (a1)+,d2\n        move.l 4(a1),d3\n'
 s+='        move.l d0,d4\n        or.l d1,d4\n'
 if kind=='kart':s+='        or.l d2,d4\n        or.l d3,d4\n'
 s+='        bne .nonempty\\@\n        adda.w #32,a3\n        bra .block_done\\@\n.nonempty\\@:\n'
 # Explicit labels are generated below.
 s+='        moveq #0,d6\n.group\\@:\n'
 if kind=='hud':
  s+='''        bfextu d1{d6:4},d4
        lsl.w #4,d4
        bfextu d0{d6:4},d5
        or.w d5,d4
        lea (a2,d4.w*8),a4
        move.l (a4),d5
        cmp.l #-1,d5
        beq .skip\\@
        and.l (a3),d5
        or.l 4(a4),d5
        move.l d5,(a3)
'''
 else:
  s+='''        bfextu d3{d6:2},d4
        lsl.w #2,d4
        bfextu d2{d6:2},d5
        or.w d5,d4
        lsl.w #2,d4
        bfextu d1{d6:2},d5
        or.w d5,d4
        lsl.w #2,d4
        bfextu d0{d6:2},d5
        or.w d5,d4
        lea (a2,d4.w*4),a4
        move.w (a4),d5
        cmp.w #-1,d5
        beq .skip\\@
        and.w (a3),d5
        or.w 2(a4),d5
        move.w d5,(a3)
'''
 s+=f'''.skip\\@:
        addq.l #{width},a3
        addq.l #{width},d6
        cmp.w #32,d6
        bne .group\\@
.block_done\\@:
        endr
        lea 8(a0),a0
'''
 if kind=='kart':s+='        lea 8(a1),a1\n'
 s+='''        lea 256(a3),a3
        dbra d7,.row
.return:
        movem.l (sp)+,d2-d7/a2-a6
        rts
.fallback:
        movem.l (sp)+,d2-d7/a2-a6
'''+f'        bra {label}_slow\n'
 # Explicit duplicate block labels; no dependency on assembler macro expansion IDs.
 start=s.index('        rept 2\n');end=s.index('        endr\n',start)
 block=s[start+len('        rept 2\n'):end]
 s=s[:start]+block.replace('\\@','_first')+block.replace('\\@','_second')+s[end+len('        endr\n'):]
 # Fallback needs original a2 LUT, which the fast path changed only after all
 # fallback checks. All later exits are returns, not fallback.
 (R/'prototype'/filename).write_text('; Grouped fast path for fully visible width; exact original fallback.\n'+s+'\n'+old)
