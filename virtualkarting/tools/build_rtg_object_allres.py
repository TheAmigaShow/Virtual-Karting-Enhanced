"""Isolated successor to the accepted stronger-filter milestone; AGA untouched."""
from pathlib import Path
import subprocess,shutil,os,json,hashlib
R=Path(__file__).resolve().parents[1];M=R/'milestones/2026-12-11-stronger-filter';S=M/'snapshot';W=R/'work/rtg-object-allres';P=W/'prototype';P.mkdir(parents=True,exist_ok=True)
shutil.copytree(S/'work/mipmap/prototype',P,dirs_exist_ok=True)
s=(P/'rtg_object.c').read_text();s=s.replace('static s32 rtg_ceildiv','/* One render-thread scratch area; no per-frame allocation or large stack. */\nstatic u32 rtg_object_offsets[1920];\nstatic s32 rtg_ceildiv',1)
s=s.replace('/* Small modes hoist source orientation/clamping out of the pixel loop.','/* All supported modes hoist source orientation/clamping out of the pixel loop.')
s=s.replace('if(p->width==320 && (p->height==240 || p->height==256)) {','if(p->width<=1920) {').replace('u32 offsets[320],n=0,k,across=first;','u32 *offsets=rtg_object_offsets,n=0,k,across=first;')
(P/'rtg_object.c').write_text(s)
# Keep benchmark baseline helpers/assets frozen with the accepted source.
for n in ['layout.i','edges.i','assets.i','notice.i']:
 shutil.copy2(S/'work/mipmap'/n,W/n)
for p in (S/'work/mipmap').glob('*.mips'):shutil.copy2(p,W/p.name)
for p in (S/'work/mipmap').glob('notice-*.bin'):shutil.copy2(p,W/p.name)
for p in list(P.glob('*.s'))+list(W.glob('*.i')):
 text=p.read_text().replace('work/mipmap/','work/rtg-object-allres/')
 p.write_text(text)
env=dict(os.environ,LD_LIBRARY_PATH=str(R/'toolchain/gcc-m68k/usr/lib/x86_64-linux-gnu'))
subprocess.run([str(R/'toolchain/gcc-m68k/usr/bin/m68k-linux-gnu-gcc-14'),'-B'+str(R/'toolchain/gcc-m68k/usr/bin')+'/', '-m68030','-O2','-ffreestanding','-fno-builtin','-fno-pic','-fno-common','-fno-jump-tables','-c',str(P/'rtg_layout.c'),'-o',str(W/'layout.o')],cwd=R,env=env,check=True)
subprocess.run([str(R/'.venv/bin/python'),'tools/elf_to_vasm.py',str(W/'layout.o'),str(W/'layout.i')],cwd=R,check=True)
f=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION','RTG_VARIABLE']
outputs=[('VK-Objects-RTG',[])]+[(f'VK-Objects-RTG-Test-{w}-{h}',['RTGV_NATIVE_TEST',f'RTGV_TEST_WIDTH={w}',f'RTGV_TEST_HEIGHT={h}','RTGD_AROS_TEST']) for w,h in [(320,200),(320,256),(854,480),(1920,1080)]]
for name,extra in outputs:
 subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+x+('' if '=' in x else '=1') for x in f+extra]+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(P/'vk_live_rtg.s')],cwd=R,check=True)
report={'source_milestone':str(M.relative_to(R)),'extra_scratch_bytes':1920*4,'per_frame_allocations':0,'AGA_unchanged':True,'binaries':{n:hashlib.sha256((R/'build'/n).read_bytes()).hexdigest() for n,_ in outputs}}
(R/'analysis/rtg-object-allres-build.json').write_text(json.dumps(report,indent=2)+'\n');print('All-resolution object RTG builds ready; 7680-byte reusable scratch; AGA unchanged.')
