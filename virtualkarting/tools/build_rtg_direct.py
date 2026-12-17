from pathlib import Path
import shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'work/rtg-direct/prototype';P.mkdir(parents=True,exist_ok=True)
shutil.copytree(R/'prototype',P,dirs_exist_ok=True)
p=P/'rtg_scene_bridge.s';s=p.read_text().replace('rtgv_render_scene:\n','''rtgv_render_scene:
        bsr rtgd_begin
        bsr rtgv_render_scene_body
        bsr rtgd_end
        rts
rtgv_render_scene_body:
''',1);p.write_text(s)
p=P/'native_session.s';s=p.read_text().replace('        tst.b rtgv_legacy_fast\n        bne .rtgv_results_ready','''        tst.b rtgd_rendered
        bne .rtgd_materialize
        tst.b rtgv_legacy_fast
        bne .rtgv_results_ready
.rtgd_materialize:''');p.write_text(s)
p=P/'vk_live_rtg.s';s=p.read_text().replace('        bsr live_setup','        bsr live_setup\n        bsr rtgd_open',1)
s=s.replace('.loop:\n','.loop:\n        clr.b rtgd_rendered\n',1)
s=s.replace('        move.l gfxbase,a6\n        move.l rtg_screen,a0\n        lea 84(a0),a0','''        bsr rtgd_present
        tst.l d0
        bne .direct_presented
        move.l gfxbase,a6
        move.l rtg_screen,a0
        lea 84(a0),a0''',1)
s=s.replace('        bsr rtgv_transition_finish','.direct_presented:\n        bsr rtgv_transition_finish',1)
s=s.replace('        move.l gfxbase,a6\n        jsr -270(a6)', '        tst.b rtgd_flipped\n        bne .direct_paced\n        move.l gfxbase,a6\n        jsr -270(a6)\n.direct_paced:',1)
s=s.replace('.quit:\n','.quit:\n        bsr rtgd_snapshot\n',1)
s=s.replace('.cleanup:\n','.cleanup:\n        bsr rtgd_close\n',1)
s=s.replace('        lea status_name,a0','''        lea rtgd_name,a0
        lea rtgd_status,a1
        moveq #12,d3
        bsr write_file
        lea status_name,a0''',1)
s+="\n        include 'prototype/rtg_direct.s'\n";p.write_text(s)
f=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION','RTG_VARIABLE']
for name,extra in [('VK-Direct-RTG-Experimental',[])]+[(f'VK-Direct-RTG-Test{suffix}',['RTGV_NATIVE_TEST=1','RTGV_TEST_WIDTH=320',f'RTGV_TEST_HEIGHT={height}','RTGD_AROS_TEST=1']) for suffix,height in [('',200),('-256',256)]]:
 subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030']+['-D'+x+'=1' for x in f]+['-D'+x for x in extra]+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(p)],cwd=R,check=True)
