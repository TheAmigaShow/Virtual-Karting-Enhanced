"""Build only the isolated experimental RTG viewport executable and CPU fixtures.
Never replaces VK-Intro-AGA/RTG or a published milestone archive.
"""
from pathlib import Path
import os,subprocess
R=Path(__file__).resolve().parents[1]
def run(args,**kw):subprocess.run(args,cwd=R,check=True,**kw)
run(['python3','tools/build_rtg_sky_curve.py'])
env=dict(os.environ,LD_LIBRARY_PATH=str(R/'toolchain/gcc-m68k/usr/lib/x86_64-linux-gnu'))
run([str(R/'toolchain/gcc-m68k/usr/bin/m68k-linux-gnu-gcc-14'),'-B'+str(R/'toolchain/gcc-m68k/usr/bin/')+'/', '-m68030','-O2','-ffreestanding','-fno-builtin','-fno-pic','-fno-common','-fno-jump-tables','-c','prototype/rtg_layout.c','-o','build/rtg_layout.o'],env=env)
run(['python3','tools/elf_to_vasm.py','build/rtg_layout.o','build/rtg_layout.i'])
vasm='toolchain/vasm/vasmm68k_mot'
for name in ['rtg_layout','rtg_platform','rtg_player','rtg_player_assets','rtg_scene','rtg_affine','rtg_hud','rtg_hud_assets','rtg_art_palette']:
 run([vasm,'-quiet','-m68030','-Fhunkexe','-o',f'build/{name}.hunk',f'prototype/{name}_test.s'])
flags=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION','RTG_VARIABLE']
run([vasm,'-quiet','-m68030']+['-D'+f+'=1' for f in flags]+['-Fhunkexe','-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o','build/VK-Viewport-RTG-Internal','prototype/vk_live_rtg.s'])
