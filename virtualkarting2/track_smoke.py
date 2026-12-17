import sys,os,time,subprocess
from pathlib import Path
for mode in sys.argv[1:]:
 name='VK2-'+mode
 env=dict(os.environ,LD_PRELOAD=str(Path('../virtualkarting/build/sdl_video_init_workaround.so').resolve()),VK_XRANDR='1',VK_CAPTURE_SECONDS='5,8,11,14,17,20,23,26,29',VK_TEST_FOLDER=mode)
 p=subprocess.Popen([sys.executable,'tools/run_aros_display.py',name,mode+'.fs-uae'],env=env)
 def key(*args):subprocess.run([sys.executable,'tools/emulator_input.py',*args],check=True)
 time.sleep(6)
 if p.poll()!=None:break
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 for k in range(1,7):
  if k==4:key('key','2')
  key('key','F'+str(k))
  time.sleep(2.86)
 key('key','1');key('key','r');time.sleep(2)
 key('key','Escape')
 p.wait(timeout=20)
 print(mode,'returned:',Path('emulation/dh0',mode,'display-returned.txt').exists(),flush=True)
