"""Run the released AGA binary on an isolated AROS volume."""
import os,sys,time,subprocess,shutil
from pathlib import Path
root=Path('emulation/dh0/AGA09')
assert not list(root.glob('VK2-Profile.?')), 'use an empty test drawer'
shutil.copyfile('build/VK2-AGA','build/VK2-Check09')
env=dict(os.environ,VK_CAPTURE_SECONDS='2,3,4,5,7,10,13,16,19,22,25,28,32',VK_TEST_FOLDER='AGA09')
proc=subprocess.Popen([sys.executable,'tools/run_aros_display.py','VK2-Check09','AGA.fs-uae'],env=env)
def send(*args):subprocess.run([sys.executable,'tools/emulator_input.py',*args],check=True)
time.sleep(7)
info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
send('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
for k,pause in [('Return',2.8),('2',2.8),('Return',2.8),('1',2.8),('2',0.2),('g',2.7),('Tab',0.3),('F4',2.5),('Tab',0.2),('BackSpace',2.5),('Escape',0)]:
 send('key',k); time.sleep(pause)
assert proc.wait(timeout=16)==0
assert (root/'display-returned.txt').exists() and list(root.glob('VK2-Profile.?'))
