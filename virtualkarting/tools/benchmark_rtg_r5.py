"""Frozen R4 versus R5 at five resolutions; identical simulation per run."""
from pathlib import Path
import os,subprocess,shutil,struct,sys
R=Path(__file__).resolve().parents[1];W=R/'work/rtg-r5-bench';W.mkdir(exist_ok=True)
D=R/'analysis/rtg-r5-bench';D.mkdir(exist_ok=True)
flags=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION','RTG_VARIABLE','RTGV_NATIVE_TEST']
env=dict(os.environ,LD_LIBRARY_PATH=str(R/'toolchain/gcc-m68k/usr/lib/x86_64-linux-gnu'))
def run(a,**kw):subprocess.run(a,cwd=R,check=True,**kw)
for label in ['old','new']:
 P=W/label;shutil.copytree(R/('work/rtg-r5-baseline/prototype' if label=='old' else 'work/rtg-r5-renderer-only'),P,dirs_exist_ok=True)
 obj=W/(label+'.o');inc=W/(label+'.i')
 run([str(R/'toolchain/gcc-m68k/usr/bin/m68k-linux-gnu-gcc-14'),'-B'+str(R/'toolchain/gcc-m68k/usr/bin/')+'/', '-m68030','-O2','-ffreestanding','-fno-builtin','-fno-pic','-fno-common','-fno-jump-tables','-c',str(P/'rtg_layout.c'),'-o',str(obj)],env=env)
 run(['python3','tools/elf_to_vasm.py',str(obj),str(inc)])
 for width,height in [(320,200),(320,240),(320,256),(640,480),(1280,720)]:
  name=f'VK-R5-{label}-{width}-{height}'
  if (D/(name+'-live-rtg.chunky')).exists():continue
  harness=(R/'work/rtg-benchmark-320/bench.s').read_text().replace('#199,d3',f'#{height-1},d3').replace('#319,d2',f'#{width-1},d2').replace('#320,d4',f'#{width},d4').replace('#32,','#8,').replace('dc.l 32','dc.l 8').replace('bench_run:\n','bench_run:\n        move.l rtgv_surface,rtgv_framebuffer\n')
  hp=W/(name+'.s');hp.write_text(harness)
  source=(P/'vk_live_rtg.s').read_text().replace("'build/rtg_layout.i'",repr(str(inc))).replace('        bsr live_clock_open','        bsr live_clock_open\n        bsr bench_run\n        bra .quit',1)+f"\n        include '{hp}'\n"
  sp=W/(name+'-main.s');sp.write_text(source)
  run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+f+'=1' for f in flags]+[f'-DRTGV_TEST_WIDTH={width}',f'-DRTGV_TEST_HEIGHT={height}','-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(sp)])
  if '--build-only' in sys.argv:continue
  folder=R/'emulation/dh0/R5Bench';folder.mkdir(exist_ok=True)
  for f in ['benchmark-320.bin','live-trace.bin','rtg-status.bin','live-rtg.chunky']:(folder/f).unlink(missing_ok=True)
  run([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,'aros-runtime-rtg.fs-uae'],env=dict(os.environ,VK_CAPTURE_SECONDS='60' if width>640 else '25',VK_TEST_FOLDER='R5Bench',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so')))
  assert (folder/'display-returned.txt').exists()
  assert struct.unpack('>2I',(folder/'rtg-status.bin').read_bytes())[0]==0
  assert len((folder/'live-rtg.chunky').read_bytes())==width*height
  for f in ['benchmark-320.bin','live-trace.bin','live-rtg.chunky']:shutil.copyfile(folder/f,D/(name+'-'+f))
  print('PASS',name,flush=True)
