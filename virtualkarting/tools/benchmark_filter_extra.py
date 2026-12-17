"""Frozen cockpit/overhead and three real scripted flyover poses per track."""
from pathlib import Path
import os,subprocess,shutil,struct,json
R=Path(__file__).resolve().parents[1];W=R/'work/filter-extra';S=R/'milestones/2026-12-11-stronger-filter/snapshot';D=R/'analysis/filter-extra-bench';D.mkdir(exist_ok=True)
f=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION']
h=(S/'work/mipmap/bench.s').read_text().replace('#392','#968').replace('dcb.l 96,0','dcb.l 240,0').replace('BENCH_HEIGHT*12','BENCH_HEIGHT*30')
h=h.replace('        clr.b clock_enabled','        move.l #camera_data,camera_pointer\n        clr.w mip_notice_frames\n        clr.b clock_enabled',1)
h=h.replace('.view:\n','.view:\n        tst.b flyover_active\n        beq .no_restore\n        bsr flyover_finish\n.no_restore:\n')
a='''        tst.l d6
        beq .view_ready
        clr.b snapshot_main+$c7dc
.view_ready:
'''
b='''        tst.l d6
        beq .view_ready
        cmp.l #1,d6
        bne .flyover
        clr.b snapshot_main+$c7dc
        bra .view_ready
.flyover:
        bsr flyover_begin
        move.l #50-1,d4
        cmp.l #2,d6
        beq .fly_tick
        move.l #500-1,d4
        cmp.l #3,d6
        beq .fly_tick
        move.l #1000-1,d4
.fly_tick:
        bsr flyover_tick
        dbra d4,.fly_tick
.view_ready:
'''
assert a in h;h=h.replace(a,b).replace('        cmp.l #2,d6','        cmp.l #5,d6') # restore tick selector below
h=h.replace('move.l #50-1,d4\n        cmp.l #5,d6','move.l #50-1,d4\n        cmp.l #2,d6')
h=h.replace('        bsr bench_capture','        bsr capture_camera\n        bsr bench_capture')
h=h.replace('        st clock_enabled','        lea camera_name,a0\n        lea camera_data,a1\n        move.l #30*28,d3\n        bsr bench_write\n        st clock_enabled',1)
h+='''
        section code,code
capture_camera:
        movem.l d0-d1/a0-a1,-(sp)
        lea snapshot_main+$8494,a0
        move.l camera_pointer,a1
        rept 5
        move.l (a0)+,(a1)+
        endr
        moveq #0,d0
        move.b live_affine_mode,d0
        move.l d0,(a1)+
        move.l snapshot_main+$c83e,d0
        sub.l #snapshot_h7,d0
        move.l d0,(a1)+
        move.l a1,camera_pointer
        movem.l (sp)+,d0-d1/a0-a1
        rts
        section camera_meta,data
camera_name: dc.b 'PROGDIR:filter-cameras.bin',0
        even
        section camera_state,bss
camera_pointer: ds.l 1
camera_data: ds.l 30*7
'''
(W/'bench.s').write_text(h)
for backend,height in [('AGA',200),('RTG',200),('RTG',256)]:
 for v in ['previous','off','strong','extra']:
  src=(S/'work/mipmap/prototype' if backend=='AGA' else R/'work/rtg-object-allres/prototype') if v=='previous' else W/'prototype'
  P=W/f'bench-{backend}-{v}-{height}';shutil.copytree(src,P,dirs_exist_ok=True)
  if v=='previous':
   for p in P.glob('*.s'):
    st=p.read_text().replace('work/mipmap/',str(S/'work/mipmap')+'/');p.write_text(st)
  main=P/('vk_live_aga.s' if backend=='AGA' else 'vk_live_rtg.s')
  if backend=='AGA':
   p=P/'vk_display_integration.s';st=p.read_text().replace('.frames:\n','        bsr bench_run\n        move.l back_buffer,front_buffer\n        bra .restore\n.frames:\n',1)
  else:p=main;st=p.read_text().replace('        bsr live_clock_open','        bsr live_clock_open\n        bsr bench_run\n        bra .quit',1)
  p.write_text(st+"\n        include 'work/filter-extra/bench.s'\n")
  ex=['BENCH_AGA','AGA_DIRECT_LOW','AGA_FIXED_C2P'] if backend=='AGA' else ['RTG_VARIABLE','BENCH_DIRECT','RTGV_NATIVE_TEST','RTGV_TEST_WIDTH=320',f'RTGV_TEST_HEIGHT={height}','RTGD_AROS_TEST']
  if v!='previous':ex+=[f'MIP_TEST={dict(off=0,strong=1,extra=2)[v]}']
  name=f'VK-FB-{backend}-{v}-{height}'
  subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+x+('' if '=' in x else '=1') for x in f+ex]+[f'-DBENCH_HEIGHT={height}','-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(main)],cwd=R,check=True)
for repeat,order in [(1,['previous','off','strong','extra']),(2,['extra','strong','off','previous'])]:
 for backend,height in [('AGA',200),('RTG',200),('RTG',256)]:
  for v in order:
   prefix=f'{backend}-{height}-{v}-{repeat}'
   if (D/(prefix+'-filter-cameras.bin')).exists():continue
   folder=R/'emulation/dh0/FilterExtraBench';folder.mkdir(exist_ok=True)
   names=['mipmap-benchmark.bin','mipmap-frames.bin','live-trace.bin','filter-cameras.bin']+(['direct-status.bin'] if backend=='RTG' else [])
   for n in names:(folder/n).unlink(missing_ok=True)
   env=dict(os.environ,VK_CAPTURE_SECONDS='60',VK_EARLY_RETURN='1',VK_TEST_FOLDER='FilterExtraBench',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
   subprocess.run([str(R/'.venv/bin/python'),'tools/run_aros_display.py',f'VK-FB-{backend}-{v}-{height}','aros-object-allres.fs-uae'],cwd=R,env=env,check=True)
   assert (folder/'display-returned.txt').exists(),prefix
   assert (folder/'mipmap-benchmark.bin').stat().st_size==968,prefix
   assert (folder/'mipmap-frames.bin').stat().st_size==320*height*30,prefix
   assert (folder/'filter-cameras.bin').stat().st_size==840,prefix
   if backend=='RTG':assert struct.unpack('>3I',(folder/'direct-status.bin').read_bytes())[:2]==(1,1)
   for n in names:shutil.copyfile(folder/n,D/(prefix+'-'+n))
   print('PASS',prefix,flush=True)
