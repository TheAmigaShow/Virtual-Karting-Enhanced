from pathlib import Path
import subprocess,os,shutil,struct
R=Path(__file__).resolve().parents[1];W=R/'work/rtg-direct-bench';D=R/'analysis/rtg-direct-bench';D.mkdir(exist_ok=True)
f=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION','RTG_VARIABLE','RTGV_NATIVE_TEST']
for label in ['milestone','direct']:
 P=R/('prototype' if label=='milestone' else 'work/rtg-direct/prototype')
 s=(P/'vk_live_rtg.s').read_text().replace('        bsr live_clock_open','        bsr live_clock_open\n        bsr bench_run\n        bra .quit',1)+"\n        include 'work/rtg-direct-bench/bench.s'\n"
 p=W/(label+'.s');p.write_text(s)
 for h in [200,256]:
  name=f'VK-DB-{label}-{h}'
  subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+v+'=1' for v in f]+['-DRTGV_TEST_WIDTH=320',f'-DRTGV_TEST_HEIGHT={h}']+(['-DBENCH_DIRECT=1','-DRTGD_AROS_TEST=1'] if label=='direct' else [])+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(p)],cwd=R,check=True)
for label,h,repeat in [(l,h,n) for n,order in [(1,['milestone','direct']),(2,['direct','milestone'])] for l in order for h in [200,256]]:
 dest=D/f'{label}-{h}-{repeat}'
 if Path(str(dest)+'-direct-benchmark.bin').exists():continue
 folder=R/'emulation/dh0/DirectBench';folder.mkdir(exist_ok=True)
 for n in ['direct-benchmark.bin','direct-status.bin','live-trace.bin','live-rtg.chunky']:(folder/n).unlink(missing_ok=True)
 env=dict(os.environ,VK_CAPTURE_SECONDS='25',VK_TEST_FOLDER='DirectBench',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
 subprocess.run([str(R/'.venv/bin/python'),'tools/run_aros_display.py',f'VK-DB-{label}-{h}','aros-direct-full.fs-uae'],cwd=R,env=env,check=True)
 assert (folder/'display-returned.txt').exists()
 assert (folder/'direct-benchmark.bin').stat().st_size==392
 assert (folder/'live-rtg.chunky').stat().st_size==320*h
 if label=='direct':
  status=struct.unpack('>3I',(folder/'direct-status.bin').read_bytes());assert status[:2]==(1,1) and status[2]==216,status
 for n in ['direct-benchmark.bin','live-trace.bin','live-rtg.chunky']+(['direct-status.bin'] if label=='direct' else []):shutil.copyfile(folder/n,str(dest)+'-'+n)
 print('PASS',label,h,repeat,flush=True)
