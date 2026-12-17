"""Off/Strong/Extra ground filtering and opening flyover, preserving object update."""
from pathlib import Path
import os,shutil,subprocess,json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1];W=R/'work/filter-extra';P=W/'prototype';P.mkdir(parents=True,exist_ok=True)
shutil.copytree(R/'work/rtg-object-allres/prototype',P,dirs_exist_ok=True)
shutil.copy2(R/'work/rtg-object-allres/layout.i',W/'layout.i')
for p in P.glob('*.s'):p.write_text(p.read_text().replace('work/rtg-object-allres/','work/filter-extra/'))
pal=np.frombuffer((R/'build/integration-palette.rgb').read_bytes(),np.uint8).reshape(256,3).astype(np.int32);lut=np.frombuffer((R/'build/race-track-lut.bin').read_bytes(),np.uint8)
assets=['        section mip_assets,data','        cnop 0,16','mip_tracks:']+[f'        dc.l mip_track_{t}' for t in range(3)]
for t in range(3):
 tex=lut[np.frombuffer((R/f'build/session-track-{t}.bin').read_bytes()[0x5000:0x85000],np.uint8)].reshape(1024,512);candidates=np.unique(tex);rgb=pal[tex];blob=b''
 for lev in range(1,5):
  n=1<<lev;h,w=1024//n,512//n;flat=((rgb.reshape(h,n,w,n,3).sum(axis=(1,3))+n*n//2)//(n*n)).reshape(-1,3);result=np.empty(len(flat),np.uint8)
  for i in range(0,len(flat),2048):
   d=flat[i:i+2048,None,:]-pal[candidates][None,:,:];result[i:i+2048]=candidates[(d*d).sum(axis=2).argmin(axis=1)]
  blob+=result.tobytes()
 assert blob[:163840]==(R/f'work/rtg-object-allres/track-{t}.mips').read_bytes()
 (W/f'track-{t}.mips').write_bytes(blob);assets.append(f'mip_track_{t}: incbin "work/filter-extra/track-{t}.mips"')
(W/'assets.i').write_text('\n'.join(assets)+'\n')
offsets=[0,131072,163840,172032];thresholds=[43691,87382,174763,349526]
def mapping(level,idx,tmp):
 return f'''        move.l {idx},{tmp}
        lsr.l #{level*2},{idx}
        and.l #${(0x7ffff>>(level*2))&~((512>>level)-1):x},{idx}
        lsr.l #{level},{tmp}
        and.l #{(512>>level)-1},{tmp}
        or.l {tmp},{idx}
'''
def select(value,level):
 s=f'''        cmp.b #2,mip_enabled
        beq .extra
        moveq #0,{level}
        cmp.l #$10000,{value}
        blo .selected
        moveq #1,{level}
        cmp.l #$20000,{value}
        blo .selected
        moveq #2,{level}
        bra .selected
.extra:
        moveq #0,{level}
'''
 for l,t in enumerate(thresholds):s+=f'        cmp.l #{t},{value}\n        blo .selected\n        moveq #{l+1},{level}\n'
 return s+'.selected:\n'
module='''        section mip_data,data
        dc.b 'VKMP'
        dc.l mip_enabled,session_input,vk_span1x1_fast,vk_span_low,mip_texture,flyover_active
        ifd RTG_VARIABLE
        dc.l rtg_ground_cached
        else
        dc.l 0
        endif
mip_enabled: dc.b 2
        even
mip_notice_frames: dc.w 0
mip_texture: dc.l mip_track_0
        section code,code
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
'''+select('d2','d3')+'        rts\n'
for file,label,full in [('ground_fast.s','vk_span1x1_fast',True),('span_low.s','vk_span_low',False)]:
 source=(R/'prototype'/file).read_text();original=label+'_original';clones=''
 for l in range(1,5):clones+=source.replace(label,label+f'_mip{l}').replace('        move.b (a1,d2.l),(a0)+',mapping(l,'d2','d3')+'        move.b (a1,d2.l),(a0)+')+'\n'
 wrapper=f'''{label}:
        tst.b mip_enabled
        beq {original}
        moveq #{0 if full else 1},d4
        bsr mip_select
        tst.l d3
        beq {original}
        move.l a1,-(sp)
        move.l mip_texture,a1
'''
 for l in range(1,4):wrapper+=f'        cmp.l #{l},d3\n        beq .level{l}\n'
 wrapper+='        bra .level4\n'
 for l,off in enumerate(offsets,1):wrapper+=f'.level{l}:\n'+(f'        adda.l #{off},a1\n' if off else '')+f'        bsr {label}_mip{l}\n        bra .done\n'
 wrapper+='.done:\n        move.l (sp)+,a1\n        rts\n'
 (P/file).write_text(wrapper+source.replace(label,original)+clones+f'\n{label}_loop equ {original}_loop\n{label}_loop_end equ {original}_loop_end\n')
source=(R/'prototype/rtg_fast320.s').read_text();start=source.index('rtg_ground_cached:');end=source.index('\nrtg_',start+5)
for l in range(1,5):module+=source[start:end].replace('rtg_ground_cached:',f'rtg_ground_mip{l}:').replace('        and.l #$7ffff,d5','        and.l #$7ffff,d5\n'+mapping(l,'d5','d4').rstrip())+'\n'
wrapper='''rtg_ground_cached:
        tst.b mip_enabled
        beq rtg_ground_cached_original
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
'''+select('d0','d1')+'''        tst.l d1
        beq rtg_ground_cached_original
        move.l mip_texture,a0
'''
for l in range(1,4):wrapper+=f'        cmp.l #{l},d1\n        beq .level{l}\n'
wrapper+='        bra .level4\n'
for l,off in enumerate(offsets,1):wrapper+=f'.level{l}:\n'+(f'        adda.l #{off},a0\n' if off else '')+f'        move.l a0,8(sp)\n        bra rtg_ground_mip{l}\n'
(P/'rtg_fast320.s').write_text(source.replace('rtg_ground_cached:','rtg_ground_cached_original:',1)+'\n        section code,code\n'+wrapper)
module+="        section mip_state,bss\nmip_native_allowed: ds.l 1\n        include 'work/filter-extra/assets.i'\n";(P/'mipmap.s').write_text(module)
p=P/'preview_input.s';s=p.read_text();assert 'eori.b #1,mip_enabled' in s;s=s.replace('        eori.b #1,mip_enabled','''        addq.b #1,mip_enabled
        cmp.b #3,mip_enabled
        blo .mip_notice
        clr.b mip_enabled
.mip_notice:''');p.write_text(s)
p=P/'rtg_scene_bridge.s';s=p.read_text().replace('        tst.b flyover_active\n        bne .mip_edges_done\n','');p.write_text(s)
# Scalar odd-sized 2x2 fallback uses the same state/thresholds/maps.
p=P/'mipmap_edges.c';s=p.read_text().replace('extern const u8 *mip_texture;','extern const u8 *mip_texture;\nextern u8 mip_enabled;').replace('u32 sx,sy,ax,ay,mx,my,footprint,level;','u32 sx,sy,ax,ay,mx,my,footprint,level,base,mask,xmask;')
s=s.replace('if(footprint<0x10000u)continue;level=footprint>=0x20000u?2:1;','''if(mip_enabled==2) {
   if(footprint<43691u)continue;
   level=footprint>=349526u?4:footprint>=174763u?3:footprint>=87382u?2:1;
  } else {if(footprint<0x10000u)continue;level=footprint>=0x20000u?2:1;}
  base=level==4?172032u:level==3?163840u:level==2?131072u:0;
  xmask=(512u>>level)-1;mask=(0x7ffffu>>(level*2))&~xmask;''')
old='v=level==2?mip_texture[131072+((index>>4)&0x7f80u)+((index>>2)&127u)]:mip_texture[((index>>2)&0x1ff00u)+((index>>1)&255u)];';assert old in s;s=s.replace(old,'v=mip_texture[base+((index>>(level*2))&mask)+((index>>level)&xmask)];');p.write_text(s)
# Prepare three state notices; all compositor operations remain in pixel memory.
font=bytes(int(x) for line in (R/'prototype/session_font.i').read_text().splitlines() if 'dc.b' in line for x in line.split('dc.b')[1].strip().split(','));black=int(pal.sum(axis=1).argmin());white=int(pal.sum(axis=1).argmax());notice=['        section mip_notice_pixels,data','        cnop 0,4']
for state,text in [('off','FILTER OFF'),('on','FILTER STRONG'),('extra','FILTER EXTRA')]:
 pixels=bytearray([black])*(128*9);left=(128-len(text)*6)//2
 for i,ch in enumerate(text):
  for y in range(7):
   for x in range(5):
    if font[(ord(ch)-32)*8+y]&(128>>x):pixels[(y+1)*128+left+i*6+x]=white
 for suffix,data in [('',bytes(pixels)),('2',np.repeat(np.repeat(np.frombuffer(pixels,np.uint8).reshape(9,128),2,axis=0),2,axis=1).tobytes()),('_planar',bytes(sum(((pixels[y*128+x*8+bit]>>plane)&1)<<(7-bit) for bit in range(8)) for plane in range(8) for y in range(9) for x in range(16)))]:
  name=f'notice-{state}{suffix}.bin';(W/name).write_bytes(data);notice.append(f'mip_notice_{state}{suffix}: incbin "work/filter-extra/{name}"')
(W/'notice.i').write_text('\n'.join(notice)+'\n');p=P/'mipmap_notice.s';s=p.read_text().replace('        tst.b flyover_active\n        bne .return\n','')
for suffix,target in [('', '.size'),('2','.place'),('_planar','.source')]:
 needle=f'        lea mip_notice_on{suffix},a1\n';s=s.replace(needle,needle+f'        cmp.b #2,mip_enabled\n        bne {target}\n        lea mip_notice_extra{suffix},a1\n')
p.write_text(s)
env=dict(os.environ,LD_LIBRARY_PATH=str(R/'toolchain/gcc-m68k/usr/lib/x86_64-linux-gnu'))
subprocess.run(['toolchain/gcc-m68k/usr/bin/m68k-linux-gnu-gcc-14','-Btoolchain/gcc-m68k/usr/bin/','-m68030','-O2','-ffreestanding','-fno-builtin','-fno-pic','-fno-common','-fno-jump-tables','-c',str(P/'mipmap_edges.c'),'-o',str(W/'edges.o')],cwd=R,env=env,check=True)
subprocess.run([str(R/'.venv/bin/python'),'tools/elf_to_vasm.py',str(W/'edges.o'),str(W/'edges.i')],cwd=R,check=True);p=W/'edges.i';p.write_text(p.read_text().replace('rtgc_','mipedge_'))
f=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION'];out=[('VK-Filter-AGA','vk_live_aga.s',['AGA_DIRECT_LOW','AGA_FIXED_C2P']),('VK-Filter-RTG','vk_live_rtg.s',['RTG_VARIABLE'])]+[(f'VK-Filter-RTG-Test-{w}-{h}','vk_live_rtg.s',['RTG_VARIABLE','RTGV_NATIVE_TEST',f'RTGV_TEST_WIDTH={w}',f'RTGV_TEST_HEIGHT={h}','RTGD_AROS_TEST']) for w,h in [(320,200),(320,256),(1920,1080)]]
for name,src,extra in out:subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+x+('' if '=' in x else '=1') for x in f+extra]+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(P/src)],cwd=R,check=True)
report={'default':'Extra','cycle':['Off','Strong','Extra'],'strong_thresholds':[65536,131072],'extra_thresholds':thresholds,'level_offsets':offsets,'texture_bytes_per_track':174080,'extra_texture_bytes_all_tracks':30720,'flyover_enabled':True,'RTG_object_update_retained':True,'binaries':{n:hashlib.sha256((R/'build'/n).read_bytes()).hexdigest() for n,_,_ in out}}
(R/'analysis/filter-extra-build.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
