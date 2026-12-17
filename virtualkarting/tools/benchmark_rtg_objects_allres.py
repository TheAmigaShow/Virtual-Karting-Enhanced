"""Paired full-scene and object-group costs, exact images, frozen milestone state."""
from pathlib import Path
import os,subprocess,shutil,struct,json,hashlib
R=Path(__file__).resolve().parents[1];W=R/'work/rtg-object-allres';S=R/'milestones/2026-12-11-stronger-filter/snapshot';D=R/'analysis/rtg-object-allres-bench';D.mkdir(exist_ok=True)
f=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION','RTG_VARIABLE','BENCH_DIRECT','RTGV_NATIVE_TEST','RTGD_AROS_TEST']
# Same clock/scene/presentation harness as the accepted milestone. Captures and
# file I/O stay outside timings. Sample object group once, not every sprite.
h=(S/'work/mipmap/bench.s').read_text().replace('320*BENCH_HEIGHT','BENCH_WIDTH*BENCH_HEIGHT')
h=h.replace('        clr.b clock_enabled','        move.l #obj_data,obj_pointer\n        clr.b clock_enabled',1)
h=h.replace('        move.l #16,bench_left','        clr.l obj_ticks\n        move.l #16,bench_left')
h=h.replace('        bsr bench_capture\n','        move.l obj_pointer,a0\n        move.l obj_ticks,(a0)+\n        move.l a0,obj_pointer\n        bsr bench_capture\n')
h=h.replace('        st clock_enabled','        lea obj_name,a0\n        lea obj_data,a1\n        moveq #48,d3\n        bsr bench_write\n        st clock_enabled',1)
h=h.replace('        dbra d0,.copy','        subq.l #1,d0\n        bpl .copy')
h+='''
        section code,code
obj_begin:
        movem.l d0-d7/a0-a6,-(sp)
        bsr bench_now
        move.l d0,obj_stamp
        movem.l (sp)+,d0-d7/a0-a6
        rts
obj_end:
        movem.l d0-d7/a0-a6,-(sp)
        bsr bench_now
        sub.l obj_stamp,d0
        add.l d0,obj_ticks
        movem.l (sp)+,d0-d7/a0-a6
        rts
        section obj_bench_data,data
obj_name: dc.b 'PROGDIR:object-group.bin',0
        even
        section obj_bench_state,bss
obj_stamp: ds.l 1
obj_ticks: ds.l 1
obj_pointer: ds.l 1
obj_data: ds.l 12
'''
(W/'bench.s').write_text(h)
for variant in ['old','new']:
 P=W/('bench-'+variant);shutil.copytree(S/'work/mipmap/prototype' if variant=='old' else W/'prototype',P,dirs_exist_ok=True)
 if variant=='old':
  for p in P.glob('*.s'):p.write_text(p.read_text().replace('work/mipmap/',str(S/'work/mipmap')+'/'))
 p=P/'rtg_scene_bridge.s';s=p.read_text();assert s.count('.objects:\n')==1 and s.count('.hud:\n')==1
 p.write_text(s.replace('.objects:\n','.objects:\n        bsr obj_begin\n').replace('.hud:\n','.hud:\n        bsr obj_end\n'))
 p=P/'vk_live_rtg.s';s=p.read_text().replace('        bsr live_clock_open','        bsr live_clock_open\n        bsr bench_run\n        bra .quit',1)+"\n        include 'work/rtg-object-allres/bench.s'\n";p.write_text(s)
 for w,ht in [(320,256),(1280,720),(1920,1080)]:
  name=f'VK-OB-{variant}-{w}-{ht}'
  subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+x+'=1' for x in f]+[f'-DRTGV_TEST_WIDTH={w}',f'-DRTGV_TEST_HEIGHT={ht}',f'-DBENCH_WIDTH={w}',f'-DBENCH_HEIGHT={ht}','-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(p)],cwd=R,check=True)
config=R/'emulation/aros-object-allres.fs-uae';config.write_text((R/'emulation/aros-direct-full.fs-uae').read_text().replace('amiga_model = A1200','amiga_model = A4000')+'\nuae_a3000mem_size = 64\nuae_z3mapping = uae\n')
for repeat,order in [(1,['old','new']),(2,['new','old'])]:
 for w,ht in [(320,256),(1280,720),(1920,1080)]:
  for v in order:
   name=f'VK-OB-{v}-{w}-{ht}';prefix=f'{v}-{w}-{ht}-{repeat}'
   if (D/(prefix+'-object-group.bin')).exists():continue
   folder=R/'emulation/dh0/ObjectAllResBench';folder.mkdir(exist_ok=True)
   names=['mipmap-benchmark.bin','object-group.bin','mipmap-frames.bin','live-trace.bin','direct-status.bin','rtg-status.bin']
   for n in names:(folder/n).unlink(missing_ok=True)
   env=dict(os.environ,VK_CAPTURE_SECONDS='60',VK_XVFB_SCREEN='1920x1080x24',VK_EARLY_RETURN='1',VK_TEST_FOLDER='ObjectAllResBench',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
   subprocess.run([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config.name],cwd=R,env=env,check=True)
   assert (folder/'display-returned.txt').exists(),prefix
   assert (folder/'mipmap-benchmark.bin').stat().st_size==392
   assert (folder/'mipmap-frames.bin').stat().st_size==w*ht*12
   assert (folder/'object-group.bin').stat().st_size==48
   assert struct.unpack('>3I',(folder/'direct-status.bin').read_bytes())[:2]==(1,1),prefix
   assert struct.unpack('>2I',(folder/'rtg-status.bin').read_bytes())[0]==0,prefix # harness bypasses normal loop byte counter
   for n in names:shutil.copyfile(folder/n,D/(prefix+'-'+n))
   print('PASS',prefix,flush=True)
(R/'analysis/rtg-object-allres-bench-config.json').write_text(json.dumps({'config':config.read_text(),'scope':'frozen three tracks, both views,1x1/2x2,16 frames/case, two reverse-order repetitions; same64MB motherboard RAM headroom for both builds/modes. Capture copies outside timing; object group includes two ReadEClock calls. Native CGX direct bitmap path, requester bypassed. Not WinUAE or physical68030 FPS.'},indent=2)+'\n')
