import os,subprocess,sys,time,json,hashlib
from pathlib import Path
for mode in sys.argv[1:]:
 name='VK2-'+mode
 wave=Path('analysis',name+'.wav').resolve()
 conf=Path('emulation',mode+'.conf').resolve()
 conf.write_text('[general]\ndrivers = wave\n[wave]\nfile = '+str(wave)+'\n')
 wave.unlink(missing_ok=True)
 cfg=Path('emulation',mode+'.fs-uae')
 cfg.with_name('sound-'+cfg.name).write_text(cfg.read_text()+'\nfloppy_drive_volume = 0\nfloppy_drive_volume_empty = 0\n')
 env=dict(os.environ,LD_PRELOAD=str(Path('../virtualkarting/build/sdl_video_init_workaround.so').resolve()),VK_XRANDR='1',VK_CAPTURE_SECONDS='5,9,15,22,29,35',VK_TEST_FOLDER=mode,VK_AUDIO_DRIVER='wave',ALSOFT_CONF=str(conf))
 p=subprocess.Popen([sys.executable,'tools/run_aros_display.py',name,'sound-'+cfg.name],env=env)
 start=time.monotonic();events=[]
 def key(*args):
  events.append((round(time.monotonic()-start,2),*args))
  subprocess.run([sys.executable,'tools/emulator_input.py',*args],check=True)
 time.sleep(6)
 assert p.poll() is None
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 key('down','Up');time.sleep(1);key('down','Left');time.sleep(.8);key('up','Left');time.sleep(1);key('up','Up')
 key('down','Down');time.sleep(1.5);key('up','Down');key('key','r')
 for i in range(5):
  key('key','m');time.sleep(2.8)
 key('key','s');time.sleep(2)
 key('key','s');time.sleep(2)
 key('key','s');key('key','r');time.sleep(2);key('key','Escape')
 p.wait(timeout=20)
 returned=Path('emulation/dh0',mode,'display-returned.txt').exists()
 print(mode,'returned:',returned,'wave',wave.stat().st_size,flush=True)
 wave.with_suffix('.json').write_text(json.dumps(dict(events=events,returned=returned,sha256=hashlib.sha256(Path('build',name).read_bytes()).hexdigest()),indent=2))
