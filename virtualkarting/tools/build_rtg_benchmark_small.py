"""R4 small-mode comparison, fixed simulation; current renderer at each height."""
from pathlib import Path
import shutil,subprocess,os
R=Path(__file__).resolve().parents[1];W=R/'work/rtg-benchmark-small';P=W/'prototype';P.mkdir(parents=True,exist_ok=True)
shutil.copytree(R/'prototype',P,dirs_exist_ok=True)
harness=(R/'work/rtg-benchmark-320/bench.s').read_text().replace('#199,d3','#255,d3').replace('benchmark-320.bin','benchmark-256.bin').replace('#32,','#16,').replace('dc.l 32','dc.l 16').replace('bench_run:\n','bench_run:\n        move.l rtgv_surface,rtgv_framebuffer\n');(W/'bench.s').write_text(harness)
p=P/'vk_live_rtg.s';source=p.read_text().replace('        bsr live_clock_open','        bsr live_clock_open\n        bsr bench_run\n        bra .quit',1)+"\n        include 'work/rtg-benchmark-small/bench.s'\n"
env=dict(os.environ,LD_LIBRARY_PATH=str(R/'toolchain/gcc-m68k/usr/lib/x86_64-linux-gnu'))
def run(a,**kw):subprocess.run(a,cwd=R,check=True,**kw)
flags=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION','RTG_VARIABLE','RTGV_NATIVE_TEST']
for height in [200,240,256]:
 label=str(height);extra=[]
 (W/'bench.s').write_text(harness.replace('#255,d3',f'#{height-1},d3'))
 obj=W/(label+'.o');inc=W/(label+'.i')
 run([str(R/'toolchain/gcc-m68k/usr/bin/m68k-linux-gnu-gcc-14'),'-B'+str(R/'toolchain/gcc-m68k/usr/bin/')+'/', '-m68030','-O2','-ffreestanding','-fno-builtin','-fno-pic','-fno-common','-fno-jump-tables',*extra,'-c',str(P/'rtg_layout.c'),'-o',str(obj)],env=env)
 run(['python3','tools/elf_to_vasm.py',str(obj),str(inc)])
 p.write_text(source.replace("'build/rtg_layout.i'",repr(str(inc))))
 run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+f+'=1' for f in flags]+['-DRTGV_TEST_WIDTH=320',f'-DRTGV_TEST_HEIGHT={height}','-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/VK-BenchSmall-'+label,str(p)])
