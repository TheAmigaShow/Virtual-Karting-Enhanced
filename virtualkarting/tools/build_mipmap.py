"""Isolated cockpit mipmap prototype; never overwrites milestone executables."""
from pathlib import Path
import shutil,subprocess,os,json,re
import numpy as np
R=Path(__file__).resolve().parents[1];W=R/'work/mipmap';P=W/'prototype';P.mkdir(parents=True,exist_ok=True)
# Refresh the isolated direct integration, then derive both experimental builds.
subprocess.run([str(R/'.venv/bin/python'),'tools/build_rtg_direct.py'],cwd=R,check=True)
shutil.copytree(R/'work/rtg-direct/prototype',P,dirs_exist_ok=True)
pal=np.frombuffer((R/'build/integration-palette.rgb').read_bytes(),np.uint8).reshape(256,3).astype(np.int32)
lut=np.frombuffer((R/'build/race-track-lut.bin').read_bytes(),np.uint8)
lines=['        section mip_assets,data','        cnop 0,16','mip_tracks:']
lines += ['        dc.l mip_track_'+str(t) for t in range(3)]
for t in range(3):
 tex=lut[np.frombuffer((R/f'build/session-track-{t}.bin').read_bytes()[0x5000:0x85000],np.uint8)].reshape(1024,512)
 candidates=np.unique(tex);rgb=pal[tex];blob=b''
 for level in [1,2]:
  n=1<<level;h,w=1024//n,512//n
  avg=(rgb.reshape(h,n,w,n,3).sum(axis=(1,3))+(n*n//2))//(n*n)
  flat=avg.reshape(-1,3);result=np.empty(len(flat),np.uint8)
  for i in range(0,len(flat),2048):
   d=flat[i:i+2048,None,:]-pal[candidates][None,:,:]
   result[i:i+2048]=candidates[(d*d).sum(axis=2).argmin(axis=1)]
  blob+=result.tobytes()
 (W/f'track-{t}.mips').write_bytes(blob)
 lines += [f'mip_track_{t}: incbin "work/mipmap/track-{t}.mips"']
(W/'assets.i').write_text('\n'.join(lines)+'\n')
# Prepare legible on/off confirmations once, never rasterise text per frame.
font=bytes(int(x) for line in (R/'prototype/session_font.i').read_text().splitlines() if 'dc.b' in line for x in line.split('dc.b')[1].strip().split(','))
black=int(pal.sum(axis=1).argmin());white=int(pal.sum(axis=1).argmax())
notice=['        section mip_notice_pixels,data','        cnop 0,4']
for state in ['off','on']:
 text='GROUND FILTER '+state.upper();pixels=bytearray([black])*(128*9);left=(128-len(text)*6)//2
 for i,ch in enumerate(text):
  for y in range(7):
   row=font[(ord(ch)-32)*8+y]
   for x in range(5):
    if row&(128>>x):pixels[(y+1)*128+left+i*6+x]=white
 for suffix,data in [('',bytes(pixels)),('2',np.repeat(np.repeat(np.frombuffer(pixels,np.uint8).reshape(9,128),2,axis=0),2,axis=1).tobytes()),('_planar',bytes(sum(((pixels[y*128+x*8+bit]>>plane)&1)<<(7-bit) for bit in range(8)) for plane in range(8) for y in range(9) for x in range(16)))]:
  name=f'notice-{state}{suffix}.bin';(W/name).write_bytes(data)
  notice.append(f'mip_notice_{state}{suffix}: incbin "work/mipmap/{name}"')
(W/'notice.i').write_text('\n'.join(notice)+'\n')
# Separate compact levels: 256x512 +128x256, full precision accumulators retained.
def mapping(level,idx,tmp):
 return f'''        move.l {idx},{tmp}
        lsr.l #{level*2},{idx}
        and.l #${(0x7ffff>>(level*2))&~((512>>level)-1):x},{idx}
        lsr.l #{level},{tmp}
        and.l #{(512>>level)-1},{tmp}
        or.l {tmp},{idx}
'''
module='''        section mip_data,data
        dc.b 'VKMP'
        dc.l mip_enabled,session_input,vk_span1x1_fast,vk_span_low,mip_texture,flyover_active
        ifd RTG_VARIABLE
        dc.l rtg_ground_cached
        else
        dc.l 0
        endif
mip_enabled: dc.b 1
        even
mip_notice_frames: dc.w 0
mip_texture: dc.l mip_track_0
        section code,code
; d6/d7 are original two-pixel increments. d4 gives sampling mode 0/1.
; Keep all coordinate bits and apply compact addressing after original wrap.
mip_select:
        move.l d7,d2
        bpl .x
        neg.l d2
.x:
        move.l d6,d3
        bpl .y
        neg.l d3
.y:
        lsl.l #7,d3
        cmp.l d3,d2
        bhs .max
        move.l d3,d2
.max:
        tst.l d4
        bne .low
        lsr.l #1,d2
.low:
        moveq #0,d3
        cmp.l #$10000,d2
        blo .done
        moveq #1,d3
        cmp.l #$20000,d2
        blo .done
        moveq #2,d3
.done:
        rts
'''
for file,label,full in [('ground_fast.s','vk_span1x1_fast',True),('span_low.s','vk_span_low',False)]:
 text=(P/file).read_text();original=label+'_original'
 # clones have local loop labels renamed and the unchanged accumulation steps.
 clones=''
 for lev in [1,2]:
  clone=text.replace(label,label+f'_mip{lev}')
  clone=clone.replace('        move.b (a1,d2.l),(a0)+',mapping(lev,'d2','d3')+'        move.b (a1,d2.l),(a0)+')
  clones+=clone+'\n'
 wrapper=f'''{label}:
        tst.b mip_enabled
        beq {original}
        tst.b flyover_active
        bne {original}
        moveq #{0 if full else 1},d4
        bsr mip_select
        tst.l d3
        beq {original}
        move.l a1,-(sp)
        move.l mip_texture,a1
        cmp.l #2,d3
        beq .quarter
        bsr {label}_mip1
        bra .done
.quarter:
        adda.l #131072,a1
        bsr {label}_mip2
.done:
        move.l (sp)+,a1
        rts
'''
 (P/file).write_text(wrapper+text.replace(label,original)+clones+f'\n{label}_loop equ {original}_loop\n{label}_loop_end equ {original}_loop_end\n')
# Track changes select prefiltered immutable maps, not a render-time filter.
p=P/'native_session.s';s=p.read_text().replace('        clr.l low_texture_source','''        move.l session_track,d0
        lea mip_tracks,a0
        move.l (a0,d0.l*4),mip_texture
        clr.l low_texture_source''');p.write_text(s)
p=P/'preview_input.s';s=p.read_text().replace('.resolution_done:\n','.resolution_done:\n        cmp.b #$57,d1\n        beq .mip_toggle\n        cmp.b #$24,d1\n        bne .mip_done\n.mip_toggle:\n        eori.b #1,mip_enabled\n        move.w #100,mip_notice_frames\n        bra .next\n.mip_done:\n');p.write_text(s)
# Preserve the milestone's compiled native projection loop byte-for-byte.
# Only odd-sized 2x2 fallback rows need a separate scalar overlay.
p=P/'rtg_scene_bridge.s';code=p.read_text().replace('        jsr rtg_scene_background\n','        jsr rtg_scene_background\n        tst.b mip_enabled\n        beq .mip_edges_done\n        tst.b flyover_active\n        bne .mip_edges_done\n        cmp.l #2,d7\n        bne .mip_edges_done\n        move.l rtgv_width,d0\n        or.l rtgv_height,d0\n        btst #0,d0\n        beq .mip_edges_done\n        jsr mip_edge_filter\n.mip_edges_done:\n');p.write_text(code)
s=(P/'rtg_fast320.s').read_text();start=s.index('rtg_ground_cached:');end=s.index('\nrtg_',start+5)
for lev in [1,2]:
 clone=s[start:end].replace('rtg_ground_cached:',f'rtg_ground_mip{lev}:')
 clone=clone.replace('        and.l #$7ffff,d5','        and.l #$7ffff,d5\n'+mapping(lev,'d5','d4').rstrip())
 module+=clone+'\n'
# Keep the native C fast path unchanged; LOD dispatch lives at the asm entry.
p=P/'rtg_fast320.s';code=p.read_text().replace('rtg_ground_cached:', 'rtg_ground_cached_original:',1)
wrapper="""rtg_ground_cached:
        tst.b mip_enabled
        beq rtg_ground_cached_original
        tst.b flyover_active
        bne rtg_ground_cached_original
        move.l 24(sp),d0
        bpl .x
        neg.l d0
.x:
        move.l 28(sp),d1
        bpl .y
        neg.l d1
.y:
        lsl.l #7,d1
        cmp.l d1,d0
        bhs .max
        move.l d1,d0
.max:
        cmp.l #$10000,d0
        blo rtg_ground_cached_original
        move.l mip_texture,a0
        cmp.l #$20000,d0
        bhs .quarter
        move.l a0,8(sp)
        bra rtg_ground_mip1
.quarter:
        adda.l #131072,a0
        move.l a0,8(sp)
        bra rtg_ground_mip2
"""
p.write_text(code+'\n        section code,code\n'+wrapper)
module+='''        section mip_state,bss
mip_native_allowed: ds.l 1
        include 'work/mipmap/assets.i'
'''
(P/'mipmap.s').write_text(module)
# Original compiled layout is retained; edge helper has independent symbols.
shutil.copyfile(R/'build/rtg_layout.i',W/'layout.i')
env=dict(os.environ,LD_LIBRARY_PATH=str(R/'toolchain/gcc-m68k/usr/lib/x86_64-linux-gnu'))
subprocess.run(['toolchain/gcc-m68k/usr/bin/m68k-linux-gnu-gcc-14','-Btoolchain/gcc-m68k/usr/bin/','-m68030','-O2','-ffreestanding','-fno-builtin','-fno-pic','-fno-common','-fno-jump-tables','-c','prototype/mipmap_edges.c','-o',str(W/'edges.o')],cwd=R,env=env,check=True)
subprocess.run([str(R/'.venv/bin/python'),'tools/elf_to_vasm.py',str(W/'edges.o'),str(W/'edges.i')],cwd=R,check=True)
p=W/'edges.i';p.write_text(p.read_text().replace('rtgc_','mipedge_'))
for file in ['vk_live_aga.s','vk_live_rtg.s']:
 p=P/file;s=p.read_text().replace("include 'build/rtg_layout.i'","include 'work/mipmap/layout.i'").replace("include 'prototype/rtg_fast320.s'","include 'rtg_fast320.s'")
 s+="\n        include 'mipmap.s'\n        include 'mipmap_notice.s'\n"
 if file=='vk_live_rtg.s':s+="        include 'work/mipmap/edges.i'\n"
 p.write_text(s)
p=P/'vk_display_integration.s';p.write_text(p.read_text().replace("include 'prototype/preview_input.s'","include 'preview_input.s'"))
p=P/'vk_display_integration.s';s=p.read_text();hook='        move.l back_buffer(pc),a1\n        bsr resolution_c2p\n';assert s.count(hook)==1;p.write_text(s.replace(hook,hook+'        bsr mip_notice_aga\n'))
p=P/'rtg_scene_bridge.s';p.write_text(p.read_text().replace('        bsr rtgd_end\n','        bsr mip_notice_rtg\n        bsr rtgd_end\n',1))
# AGA does not include native RTG spans: those unused routines still assemble.
f=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION']
def build(name,src,extra):
 subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+x+('' if '=' in x else '=1') for x in f+extra]+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(P/src)],cwd=R,check=True)
build('VK-Mipmap-AGA','vk_live_aga.s',['AGA_DIRECT_LOW','AGA_FIXED_C2P'])
build('VK-Mipmap-RTG','vk_live_rtg.s',['RTG_VARIABLE'])
for h in [200,256]:build(f'VK-Mipmap-RTG-Test-{h}','vk_live_rtg.s',['RTG_VARIABLE','RTGV_NATIVE_TEST','RTGV_TEST_WIDTH=320',f'RTGV_TEST_HEIGHT={h}','RTGD_AROS_TEST'])
subprocess.run([str(R/'.venv/bin/python'),'tools/verify_mipmap_executables.py'],cwd=R,check=True)
print('Mipmap prototype built; F8 toggles, default on. Compact maps: 163840 bytes/track.')
