"""Adapt the final VK1 viewport ABI for the VK2 camera, lists and panorama."""
from pathlib import Path
T=Path('../virtualkarting/work/track-stream/prototype')
N=Path('native')
def read(name):return (T/(name+'.s')).read_text()
def write(name,s):(N/(name+'.s')).write_text(s)
for name in ['rtg_fast320','rtg_surface','rtg_hud_assets','rtg_transition','rtg_muldiv']:
 write(name,read(name))
s=read('rtg_mode_request').replace('Virtual Karting Enhanced','Virtual Karting II Enhanced')
s=s.replace('        tst.l d0\n        beq .done\n        move.l #2,rtgv_request_status','''        tst.l d0
        bne .asl
        ; Minimal AROS ROM without ASL retains the private 320x200 mode.
        move.l gfxbase,a6
        bsr choose_rtg_mode
        move.l d0,d7
        move.l #320,rtgv_width
        move.l #200,rtgv_height
        bra .return
.asl:
        move.l #2,rtgv_request_status''')
write('rtg_mode_request',s)
s=read('rtg_player_assets').replace('snapshot_h5','h5').replace('live_pairs','pairs').replace('snapshot_main+$f19c','engine+$116c4').replace('snapshot_main+$f198','engine+$116c0')
write('rtg_player_assets',s)
s=read('rtg_scene_bridge')
s=s[:s.index('        bsr rtgd_begin')]+'''        lea h7+$5000,a0
        bsr low_texture_prepare
        bsr rtgv_render_scene_body
        bra mip_notice_rtg
rtgv_render_scene_body:
'''+s[s.index('.native:'):]
s=s[:s.index('        tst.b live_affine_mode')]+s[s.index('.perspective:'):]
s=s.replace('move.l snapshot_main+$c2ae,-(sp)','pea sky_cache').replace('move.l snapshot_main+$c83e,-(sp)','pea h7+$5000').replace('move.l snapshot_main+$c864,-(sp)','pea h16').replace('snapshot_main+$8494','engine+$c1b0')
s=s.replace('live_object_count','config+40').replace('live_objects','parts').replace('live_heads','heads')
s=s.replace('        cmp.l #32,d6\n        bls .count\n        moveq #32,d6','')
s=s[:s.index('rtgv_present_frame:')]+'''rtgv_present_frame:
        move.l session_palette_ptr,rtgv_pending_palette
        move.l #chunky,rtgv_framebuffer
        tst.b rtgv_legacy_fast
        bne .done
        move.l rtgv_surface,rtgv_framebuffer
        cmp.l #3,session_phase
        beq .done
        bra rtgv_prepare_bitmap_frame
.done:
        rts
; VK2 stores two rows per original VK1 sky row. Extract the same even
; rows the 320x200 path uses, once when the selected track changes.
sky_cache_load:
        lea h7+$85000,a0
        lea sky_cache,a1
        moveq #70,d0
.row:
        move.w #159,d1
.copy:
        move.l (a0)+,(a1)+
        dbra d1,.copy
        lea 640(a0),a0
        dbra d0,.row
        rts
        dc.b 'V2HR'
        dc.l rtgv_width,rtgv_height,rtgv_surface,rtgv_layout,rtgv_legacy_fast
        dc.l rtgv_surface_open,rtgv_player_open,rtgv_hud_open,rtgv_skymap,rtg_sky_map
        dc.l rtgv_present_frame,rtgv_framebuffer,rtgv_pending_palette
'''+s[s.index('        section rtgv_scene_state'):]+'\nsky_cache: ds.b 45440\n'
s=s.replace('lea parts,a4','lea depth_order,a4').replace('.object:\n        move.l d7,-(sp)', '.object:\n        move.l (a4),a0\n        move.l d7,-(sp)').replace('move.l (a4),-(sp)','move.l (a0),-(sp)').replace('pea 76(a4)','pea 76(a0)').replace('move.l a4,-(sp)','move.l a0,-(sp)').replace('lea 84(a4),a4','addq.l #8,a4')
write('rtg_scene_bridge',s)
s=read('mipmap_notice')
s='        section code,code\n'+s[s.index('mip_notice_rtg:'):s.index('        else\nmip_notice_aga:')].replace('live_frame_config','config')
s+='''mip_notice_off equ notice_off
mip_notice_on equ notice_strong
mip_notice_extra equ notice_extra
mip_notice_off2: incbin '../virtualkarting/work/filter-extra/notice-off2.bin'
mip_notice_on2: incbin '../virtualkarting/work/filter-extra/notice-on2.bin'
mip_notice_extra2: incbin '../virtualkarting/work/filter-extra/notice-extra2.bin'
'''
m=read('mipmap')
s+=m[m.index('rtg_ground_mip1:'):m.index('        section mip_state')]
write('rtg_mips',s)
s=(N/'RTG.s').read_text()
s=s.replace('        include \'build/rtg_layout.i\'','''        include '../virtualkarting/work/filter-extra/layout.i'
        include '../virtualkarting/work/filter-extra/edges.i'
        include 'rtg_mips.s' ''').replace("include 'prototype/rtg_","include 'rtg_")
s=s.replace('        ifnd GROUND_FAST\nrtg_rgb: ds.b 192000\n        endif','')
write('RTG','RTG_VARIABLE equ 1\n'+s)
