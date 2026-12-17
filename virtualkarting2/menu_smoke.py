import sys,os,time,subprocess
from pathlib import Path
for mode in sys.argv[1:]:
 name='VK2-'+mode
 env=dict(os.environ,LD_PRELOAD=str(Path('../virtualkarting/build/sdl_video_init_workaround.so').resolve()),VK_XRANDR='1',VK_CAPTURE_SECONDS='4,6,8,10,12,14,16,18,20,22,24,26,29,32,35',VK_TEST_FOLDER=mode)
 p=subprocess.Popen([sys.executable,'tools/run_aros_display.py',name,mode+'.fs-uae'],env=env)
 def key(*args):subprocess.run([sys.executable,'tools/emulator_input.py',*args],check=True)
 time.sleep(6)
 if p.poll()!=None:break
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 time.sleep(4.20)
 for keys in [('Left','Return'),('Return',),('Return',),('Right','Right','Right','Return'),('Right','Right'),('Return','Right','Return'),('Left','Return'),('Return',),('BackSpace','Right','Right','Return'),('Down','Right'),('Escape',)]:
  for k in keys:key('key',k);time.sleep(.12)
  time.sleep(max(0,1.98-.2*len(keys)))
 p.wait(timeout=15)
 assert Path('emulation/dh0',mode,'display-returned.txt').exists()
