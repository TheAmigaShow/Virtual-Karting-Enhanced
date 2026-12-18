import os,sys,subprocess,time,struct
from pathlib import Path
for mode in sys.argv[1:]:
 name=os.getenv('PREFIX','VK2-')+mode
 folder=os.getenv('DIR','Release10')+mode
 dh=Path('emulation/dh0',folder)
 wave=Path('/tmp/'+folder+'.wav')
 conf=Path('/tmp/'+folder+'.conf')
 conf.write_text('[general]\ndrivers = wave\n[wave]\nfile = '+str(wave)+'\n')
 env=dict(os.environ,LD_PRELOAD=str(Path('../virtualkarting/build/sdl_video_init_workaround.so').resolve()),VK_XRANDR='1',VK_CAPTURE_SECONDS='6,9,12,15,18,21,24,27,30,33',VK_TEST_FOLDER=folder,VK_AUDIO_DRIVER='wave',ALSOFT_CONF=str(conf))
 proc=subprocess.Popen([sys.executable,'tools/run_aros_display.py',name,mode+'.fs-uae'],env=env)
 def send(*args):subprocess.run([sys.executable,'tools/emulator_input.py',*args],check=True)
 time.sleep(8)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 send('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 for key,pause in [('Return',2.2),('Return',1.7),('Return',1.5),('Return',1.3),('down Up',3),('up Up',0),('m',1.8),('s',1.7),('s',1.7),('s',1.5),('2',1),('r',1.7),('Return',1.7),('Escape',0)]:
  send(*(key.split() if ' ' in key else ['key',key])); time.sleep(pause)
 proc.wait(timeout=14)
 print(mode,'returned',(dh/'display-returned.txt').exists(),wave.stat().st_size,flush=True)
 assert (dh/'display-returned.txt').exists() and wave.stat().st_size>1000000
 if name.startswith('Stall'):
  counts=struct.unpack('>11i',(dh/'stats.bin').read_bytes())
  print('wakes posts played drops fallbacks status writes effects frames during_pause writes_during_pause',counts)
  assert counts[4:6]==(0,0) and counts[9]>counts[8]>0 and counts[10]>0
