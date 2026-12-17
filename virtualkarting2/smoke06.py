import sys,os,time,subprocess
from pathlib import Path
for mode in sys.argv[1:]:
 name='VK2-'+mode
 env=dict(os.environ,LD_PRELOAD=str(Path('../virtualkarting/build/sdl_video_init_workaround.so').resolve()),VK_XRANDR='1',VK_CAPTURE_SECONDS='5,8,11,13,15,17,19,22',VK_TEST_FOLDER=mode)
 p=subprocess.Popen([sys.executable,'tools/run_aros_display.py',name,('AGA' if mode=='AGA' else 'RTG')+'.fs-uae'],env=env)
 def key(*args):subprocess.run([sys.executable,'tools/emulator_input.py',*args],check=True)
 time.sleep(6)
 if p.poll()!=None:break
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 time.sleep(4.20)
 key('key','Return');time.sleep(3.5)
 key('key','Return');time.sleep(1.8)
 key('key','2');key('key','g');time.sleep(1.65)
 key('key','F4');time.sleep(2)
 key('key','Escape')
 p.wait(timeout=15)
 print(mode,Path('emulation/dh0',mode,'display-returned.txt').exists(),list(Path('emulation/dh0',mode).glob('VK2-Profile.?')),flush=True)
