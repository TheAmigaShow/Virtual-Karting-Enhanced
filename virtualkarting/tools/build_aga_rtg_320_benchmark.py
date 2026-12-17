from pathlib import Path
import shutil,subprocess
R=Path(__file__).resolve().parents[1];W=R/'work/aga-rtg-320-bench';P=W/'prototype';P.mkdir(parents=True,exist_ok=True)
shutil.copytree(R/'prototype',P,dirs_exist_ok=True)
h=(R/'work/rtg-benchmark-320/bench.s').read_text().replace('#32,','#16,').replace('dc.l 32','dc.l 16')
start=h.index('        move.l gfxbase,a6');end=h.index('        bsr bench_now',start)
rtg=h[start:end]
h=h[:start]+'''        ifd BENCH_AGA
        lea chunky,a0
        move.l back_buffer,a1
        bsr resolution_c2p
        else
'''+rtg+'''        endif
'''+h[end:]
start=h.index('        move.l dosbase,a6');end=h.index('        movem.l (sp)+,d2-d7/a2-a6',start)
h=h[:start]+'''        move.l $4.w,a6
        lea dosname,a1
        moveq #0,d0
        jsr -552(a6)
        move.l d0,a6
        move.l #bench_name,d1
        move.l #1006,d2
        jsr -30(a6)
        move.l d0,d7
        move.l d0,d1
        move.l #bench_data,d2
        move.l #296,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
        move.l a6,a1
        move.l $4.w,a6
        jsr -414(a6)
        st clock_enabled
'''+h[end:]
h=h.replace('bench_run:\n','bench_run:\n        ifnd BENCH_AGA\n        move.l #chunky,rtgv_framebuffer\n        endif\n')
(W/'bench.s').write_text(h)
flags=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION']
def build(name,src,extra):
 subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+f+('' if '=' in f else '=1') for f in flags+extra]+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(src)],cwd=R,check=True)
# First prove the uninstrumented AGA source produces the preserved binary.
build('VK-Bench-AGA-Baseline',P/'vk_live_aga.s',['AGA_DIRECT_LOW','AGA_FIXED_C2P'])
assert (R/'build/VK-Bench-AGA-Baseline').read_bytes()==(R/'build/VK-Intro-AGA').read_bytes()
p=P/'vk_display_integration.s';s=p.read_text().replace('.frames:\n','''        bsr bench_run
        move.l back_buffer,front_buffer
        bra .restore
.frames:
''',1)+"\n        include 'work/aga-rtg-320-bench/bench.s'\n";p.write_text(s)
build('VK-Compare-AGA-320',P/'vk_live_aga.s',['AGA_DIRECT_LOW','AGA_FIXED_C2P','BENCH_AGA'])
build('VK-Bench-RTG-Baseline',P/'vk_live_rtg.s',['RTG_VARIABLE'])
assert (R/'build/VK-Bench-RTG-Baseline').read_bytes()==(R/'build/VK-Viewport-RTG-Internal').read_bytes()
p=P/'vk_live_rtg.s';s=p.read_text().replace('        bsr live_clock_open','        bsr live_clock_open\n        bsr bench_run\n        bra .quit',1)+"\n        include 'work/aga-rtg-320-bench/bench.s'\n";p.write_text(s)
build('VK-Compare-RTG-320',p,['RTG_VARIABLE','RTGV_NATIVE_TEST','RTGV_TEST_WIDTH=320','RTGV_TEST_HEIGHT=200'])
print('AGA baseline rebuild exact; comparison executables built')
