import subprocess,os,sys,shutil
from pathlib import Path
V=Path('../virtualkarting')
for variant in sys.argv[1:]:
 name='VK2-Timing-'+variant
 t=Path('bench07')/variant
 b=Path('bench07')/('tmp-'+variant)
 b.mkdir(exist_ok=True)
 def mark(label):
  return '        movem.l d0-d7/a0-a6,-(sp)\n        bsr stamp\n        move.l d0,'+label+'\n        movem.l (sp)+,d0-d7/a0-a6\n'
 s=(t/'rtg_scene_bridge.s').read_text()
 for token,lab in [('.perspective:', 'bg_start'),('.objects:', 'bg_end'),('.hud:', 'obj_end')]:
  s=s.replace(token+'\n',token+'\n'+mark(lab))
 (b/'rtg_scene_bridge.s').write_text(s)
 s=(t/'RTG.s').read_text().replace('        bsr rtgv_request_mode','        bsr measure_suite\n        bra .cleanup')+"\n        include 'bench07/time.s'\n"
 (b/'RTG.s').write_text(s)
 subprocess.run([str(V/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-DSTARTUP_FLYOVER=1','-Fhunkexe','-kick1hunks','-I'+str(b),'-I'+str(t),'-I../virtualkarting/prototype/include','-I../virtualkarting/prototype','-I../virtualkarting/vendor/kalms-c2p','-o','build/'+name,str(b/'RTG.s')],check=True)
 target=Path('emulation/dh0')/name/'render07.bin'
 target.unlink(missing_ok=True)
 env=dict(os.environ,VK_CAPTURE_SECONDS='180',VK_XVFB_SCREEN='1920x1080x24',VK_EARLY_RETURN='1',VK_TEST_FOLDER=name)
 subprocess.run([sys.executable,'tools/run_aros_display.py',name,'bench07.fs-uae'],env=env,check=True)
 shutil.copyfile(target,Path('bench07')/(variant+'.bin'))
