"""Paired unchanged milestone / mip off / mip on, frozen-state native benchmarks."""
from pathlib import Path
import shutil,subprocess,os,struct
R=Path(__file__).resolve().parents[1];W=R/'work/mipmap';D=R/'analysis/mipmap-bench';D.mkdir(exist_ok=True)
f=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION']
h=(R/'work/rtg-direct-bench/bench.s').read_text()
h=h.replace('        clr.b clock_enabled','''        ifd MIP_TEST
        move.b #MIP_TEST,mip_enabled
        endif
        move.l #bench_pixels,bench_pixel_pointer
        clr.b clock_enabled''',1)
h=h.replace('        lea 16(a5),a5','        bsr bench_capture\n        lea 16(a5),a5')
h=h.replace('        move.l dosbase,a6\n        lea bench_name,a0\n        lea bench_data,a1\n        move.l #392,d3\n        bsr write_file','''        lea bench_name,a0
        lea bench_data,a1
        move.l #392,d3
        bsr bench_write
        lea bench_pixels_name,a0
        lea bench_pixels,a1
        move.l #320*BENCH_HEIGHT*12,d3
        bsr bench_write''')
h=h.replace('bench_present:\n','''bench_present:
        ifd BENCH_AGA
        movem.l d2-d7/a2-a6,-(sp)
        lea chunky,a0
        move.l back_buffer,a1
        bsr resolution_c2p
        movem.l (sp)+,d2-d7/a2-a6
        rts
        else
''')
h=h.replace('bench_pace:\n','        endif\nbench_pace:\n        ifd BENCH_AGA\n        rts\n        endif\n')
h=h.replace('        move.l gfxbase,a6\n        jsr -270(a6)', '        ifnd BENCH_AGA\n        move.l gfxbase,a6\n        jsr -270(a6)\n        endif')
h=h.replace("'PROGDIR:direct-benchmark.bin'","'PROGDIR:mipmap-benchmark.bin'")
h+='''
        section code,code
bench_capture:
        movem.l d0-d7/a0-a6,-(sp)
        ifd BENCH_AGA
        tst.b resolution_active
        beq .source
        bsr materialize_low_frame
.source:
        lea chunky,a0
        else
        bsr rtgd_snapshot
        move.l rtgv_surface,a0
        endif
        move.l bench_pixel_pointer,a1
        move.l #320*BENCH_HEIGHT/4-1,d0
.copy:
        move.l (a0)+,(a1)+
        dbra d0,.copy
        move.l a1,bench_pixel_pointer
        movem.l (sp)+,d0-d7/a0-a6
        rts
bench_write:
        movem.l d0-d7/a0-a6,-(sp)
        move.l a0,d6
        move.l a1,a5
        move.l d3,d5
        move.l $4.w,a6
        lea dosname,a1
        moveq #0,d0
        jsr -552(a6)
        move.l d0,a6
        move.l d6,d1
        move.l #1006,d2
        jsr -30(a6)
        move.l d0,d7
        move.l d0,d1
        move.l a5,d2
        move.l d5,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
        movem.l (sp)+,d0-d7/a0-a6
        rts
        section bench_extra,data
bench_pixels_name: dc.b 'PROGDIR:mipmap-frames.bin',0
        even
        section bench_pixels,bss
bench_pixel_pointer: ds.l 1
bench_pixels: ds.b 320*BENCH_HEIGHT*12
'''
(W/'bench.s').write_text(h)
for backend,height in [('AGA',200),('RTG',200),('RTG',256)]:
 for variant in ['milestone','off','on']:
  source=R/('prototype' if backend=='AGA' else 'work/rtg-direct/prototype') if variant=='milestone' else W/'prototype'
  target=W/f'bench-{backend}-{variant}-{height}';shutil.copytree(source,target,dirs_exist_ok=True)
  main=target/('vk_live_aga.s' if backend=='AGA' else 'vk_live_rtg.s')
  if backend=='AGA':
   p=target/'vk_display_integration.s';s=p.read_text().replace('.frames:\n','        bsr bench_run\n        move.l back_buffer,front_buffer\n        bra .restore\n.frames:\n',1)
  else:
   p=main;s=p.read_text().replace('        bsr live_clock_open','        bsr live_clock_open\n        bsr bench_run\n        bra .quit',1)
  p.write_text(s+"\n        include 'work/mipmap/bench.s'\n")
  extra=['BENCH_AGA','AGA_DIRECT_LOW','AGA_FIXED_C2P'] if backend=='AGA' else ['RTG_VARIABLE','BENCH_DIRECT','RTGV_NATIVE_TEST','RTGV_TEST_WIDTH=320',f'RTGV_TEST_HEIGHT={height}','RTGD_AROS_TEST']
  if variant!='milestone':extra+=[f'MIP_TEST={1 if variant=="on" else 0}']
  name=f'VK-MB-{backend}-{variant}-{height}'
  subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+x+('' if '=' in x else '=1') for x in f+extra]+[f'-DBENCH_HEIGHT={height}','-Fhunkexe','-kick1hunks','-I'+str(target),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(main)],cwd=R,check=True)
for repeat,variants in [(1,['milestone','off','on']),(2,['on','off','milestone'])]:
 for backend,height in [('AGA',200),('RTG',200),('RTG',256)]:
  for variant in variants:
   prefix=f'{backend}-{height}-{variant}-{repeat}';out=D/prefix
   if Path(str(out)+'-mipmap-benchmark.bin').exists():continue
   folder=R/'emulation/dh0/MipmapBench';folder.mkdir(exist_ok=True)
   names=['mipmap-benchmark.bin','mipmap-frames.bin','live-trace.bin']+(['direct-status.bin'] if backend=='RTG' else [])
   for n in names:(folder/n).unlink(missing_ok=True)
   env=dict(os.environ,VK_CAPTURE_SECONDS='15',VK_TEST_FOLDER='MipmapBench',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
   subprocess.run([str(R/'.venv/bin/python'),'tools/run_aros_display.py',f'VK-MB-{backend}-{variant}-{height}','aros-direct-full.fs-uae'],cwd=R,env=env,check=True)
   assert (folder/'display-returned.txt').exists(),prefix
   assert (folder/'mipmap-benchmark.bin').stat().st_size==392
   assert (folder/'mipmap-frames.bin').stat().st_size==320*height*12
   if backend=='RTG':assert struct.unpack('>3I',(folder/'direct-status.bin').read_bytes())[:2]==(1,1)
   for n in names:shutil.copyfile(folder/n,str(out)+'-'+n)
   print('PASS',prefix,flush=True)
