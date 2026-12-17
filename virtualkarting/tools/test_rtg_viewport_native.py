"""Isolated 640x480 AROS smoke test. Test build bypasses missing ASL only.
Screenshots are observations; script does not claim visual correctness.
"""
from pathlib import Path
import os,subprocess,time,json,sys
R=Path(__file__).resolve().parents[1]
env=dict(os.environ,VK_CAPTURE_SECONDS='4,9,12,16,20,24,32',VK_TEST_FOLDER='ViewportNative',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',sys.argv[1] if len(sys.argv)>1 else 'VK-Viewport-Native-Test','aros-runtime-rtg.fs-uae'],cwd=R,env=env)
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
try:
 time.sleep(12)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 key('key','m');time.sleep(2);key('key','Return');time.sleep(4)
 key('key','Return');time.sleep(2);key('down','Up');time.sleep(4)
 key('key','2');time.sleep(4);key('up','Up');key('key','Escape')
 p.wait(timeout=20)
finally:
 if p.poll() is None:p.terminate();p.wait()
