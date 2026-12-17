from pathlib import Path
import os,subprocess,time
R=Path(__file__).resolve().parents[1]
env=dict(os.environ,VK_CAPTURE_SECONDS='4,10,16',VK_TEST_FOLDER='DisplaySetup',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py','VK-Display-Setup','aros-runtime-rtg.fs-uae'],cwd=R,env=env)
try:
 time.sleep(7)
 windows=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 wid=next(l.split()[0] for l in windows.splitlines() if 'FS-UAE' in l)
 for args in [('focus',wid),('key','Right'),('key','Right'),('key','Return')]:
  subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],check=True);time.sleep(.3)
 p.wait(timeout=25)
finally:
 if p.poll() is None:p.terminate();p.wait()
