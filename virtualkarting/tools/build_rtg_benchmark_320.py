from pathlib import Path
import shutil,subprocess,os
R=Path(__file__).resolve().parents[1];W=R/'work/rtg-benchmark-320';P=W/'prototype'
shutil.copytree(R/'prototype',P,dirs_exist_ok=True)
for name in ['rtg_layout.c','rtg_player.c','rtg_hud.c']:
 p=P/name;s=p.read_text().replace('h<240','h<200').replace('p->height<240','p->height<200')
 if name=='rtg_layout.c':s=s.replace(' if(aw<320 || ah<200)return 0;',' if(w==320 && h==200){aw=320;ah=200;}\n if(aw<320 || ah<200)return 0;')
 p.write_text(s)
p=P/'rtg_mode_request.s';s=p.read_text().replace('cmp.l #239,d0','cmp.l #199,d0');p.write_text(s)
env=dict(os.environ,LD_LIBRARY_PATH=str(R/'toolchain/gcc-m68k/usr/lib/x86_64-linux-gnu'))
def run(a,**kw):subprocess.run(a,cwd=R,check=True,**kw)
run([str(R/'toolchain/gcc-m68k/usr/bin/m68k-linux-gnu-gcc-14'),'-B'+str(R/'toolchain/gcc-m68k/usr/bin/')+'/', '-m68030','-O2','-ffreestanding','-fno-builtin','-fno-pic','-fno-common','-fno-jump-tables','-c',str(P/'rtg_layout.c'),'-o',str(W/'layout.o')],env=env)
run(['python3','tools/elf_to_vasm.py',str(W/'layout.o'),str(W/'layout.i')])
p=P/'vk_live_rtg.s';s=p.read_text().replace("'build/rtg_layout.i'","'work/rtg-benchmark-320/layout.i'").replace('        bsr live_clock_open','        bsr live_clock_open\n        bsr bench_run\n        bra .quit',1);s+="\n        include 'work/rtg-benchmark-320/bench.s'\n";p.write_text(s)
flags=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION']
for label,extra in [('Old',[]),('New',['RTG_VARIABLE=1','RTGV_NATIVE_TEST=1','RTGV_TEST_WIDTH=320','RTGV_TEST_HEIGHT=200'])]:
 run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+f+'=1' for f in flags]+['-D'+f for f in extra]+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/VK-Bench320-'+label,str(p)])
