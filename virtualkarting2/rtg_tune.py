"""Patch VK1-generated RTG spans for VK2. Only modifies generated VK2 files."""
from pathlib import Path
import sys
N=Path(sys.argv[1])
def change(file,edit):
 p=N/(file+'.s'); p.write_text(edit(p.read_text()))
def bridge(s):
 return s.replace('        jsr rtg_scene_background','        clr.l previous_panorama\n        jsr rtg_scene_background')
def sky(s):
 start=s.index('rtg_sky_span:')
 insert=s.index('        move.l 56(sp),a2',start)
 end=s.index('rtg_affine_span:',insert)
 return s[:insert]+'''        ; Successive output rows often sample the same curved panorama.
        ; Projection, LUT and step are constant within this background pass.
        move.l 72(sp),d7
        move.l d7,d0
        and.l #15,d0
        bne .sample
        cmpa.l previous_panorama,a1
        bne .new
        move.l sampled_line,a2
        lsr.l #4,d7
        subq.w #1,d7
        cmp.l #2,68(sp)
        beq .repeat2
.repeat1:
        rept 4
        move.l (a2)+,(a0)+
        endr
        dbra d7,.repeat1
        bra .done
.repeat2:
        move.l 76(sp),a4
        adda.l a0,a4
.repeatpair:
        rept 4
        move.l (a2)+,d0
        move.l d0,(a0)+
        move.l d0,(a4)+
        endr
        dbra d7,.repeatpair
        bra .done
.new:
        move.l a1,previous_panorama
        move.l a0,sampled_line
.sample:
'''+s[insert:end]+'''previous_panorama: dc.l 0
sampled_line: dc.l 0
'''+s[end:]
def ground(s):
 before='''        move.l d0,d4
        swap d4
        ext.l d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5'''
 after='''        bfexts d0{0:16},d4
        move.l d1,d5
        and.l #$7fe00,d5
        add.l d4,d5
        and.l #$7ffff,d5'''
 assert before in s
 return s.replace(before,after)
change('rtg_scene_bridge',bridge)
change('rtg_fast320',sky)
change('rtg_fast320',ground)
change('rtg_mips',ground)

def mode(s):
 # AROS 68k ASL 50.11 passes the requester itself in A1. Only on
 # that ABI do we attempt its D3 candidate. Both paths validate the
 # mode, and the final selection always goes through the normal entry.
 assert 'dc.l 0,0,rtgv_filter_mode,0,0' in s
 return (s.replace('dc.l 0,0,rtgv_filter_mode,0,0','dc.l 0,0,rtgv_asl_filter,0,0')
  .replace('        move.l #3,rtgv_request_status','''        clr.l rtgv_aros_req
        cmp.l #$0032000b,20(a5)
        bne .normal_asl
        move.l a4,rtgv_aros_req
.normal_asl:
        move.l #3,rtgv_request_status''')
  .replace('rtgv_filter_mode:\n','''rtgv_asl_filter:
        tst.l rtgv_aros_req
        beq rtgv_filter_mode
        cmpa.l rtgv_aros_req,a1
        bne rtgv_filter_mode
        move.l d3,a1
rtgv_filter_mode:
''')
  .replace('rtgv_request_status: dc.l 0','rtgv_aros_req: dc.l 0\nrtgv_request_status: dc.l 0'))
change('rtg_mode_request',mode)

def drivers(s):
 # Keep the common graphics.library presenter. Extra libraries supplement
 # missing DIPF_IS_FOREIGN on unfamiliar IDs, during startup only.
 s=s.replace('        lea rtgv_aslname,a1','''        lea rtgv_p96name,a1
        moveq #2,d0
        jsr -552(a6)
        move.l d0,rtgv_p96base
        lea cgxname,a1
        moveq #40,d0
        jsr -552(a6)
        move.l d0,cgxbase
        lea rtgv_aslname,a1''')
 s=s.replace('.return:\n        move.l d7,d0','''.return:
        move.l 4.w,a6
        move.l rtgv_p96base,d0
        beq .no_p96
        clr.l rtgv_p96base
        move.l d0,a1
        jsr -414(a6)
.no_p96:
        move.l cgxbase,d0
        beq .no_cgx
        clr.l cgxbase
        move.l d0,a1
        jsr -414(a6)
.no_cgx:
        move.l d7,d0''')
 s=s.replace('        cmp.l #$10000000,d0\n        bne .reject\n.foreign:', '''        cmp.l #$10000000,d0
        beq .foreign
        move.l rtgv_p96base,d0
        beq .try_cgx
        move.l d0,a6
        move.l d7,d0
        moveq #6,d1                  ; P96IDA_ISP96
        jsr -84(a6)                  ; p96GetModeIDAttr
        tst.l d0
        bne .foreign
.try_cgx:
        move.l cgxbase,d0
        beq .reject
        move.l d0,a6
        move.l d7,d0
        jsr -54(a6)                  ; IsCyberModeID
        tst.l d0
        beq .reject
.foreign:
        move.l gfxbase,a6''')
 return s.replace('rtgv_aros_req: dc.l 0','''rtgv_p96name: dc.b 'Picasso96API.library',0
        even
rtgv_p96base: dc.l 0
rtgv_aros_req: dc.l 0''')
def fallback(s):
 start=s.index('dump_mode_info:')
 end=s.index('write_file:',start)
 choose=s[s.index('choose_rtg_mode:',start):end]
 choose=choose[:choose.index('        suba.l a0,a0')]+'''        move.l d7,a1
        bsr rtgv_filter_mode
        tst.l d0
        beq .next
'''+choose[choose.index('        move.w rtg_modeinfo+30,d0'):]
 return (s[:start]+choose+s[end:]).replace('mode_dump_count: ds.l 1\nmode_dump: ds.b 16896\n','')
change('rtg_mode_request',drivers)
change('RTG',fallback)
