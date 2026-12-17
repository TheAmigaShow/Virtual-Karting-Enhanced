"""Native scripted-flyover -> saved-race handoff; isolated emulator only."""
import os,subprocess,time,signal,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];mode='RTG' if '--rtg' in sys.argv else 'AGA';name='VK-Flyover-'+mode
folder=R/'emulation/dh0'/('Flyover'+mode);folder.mkdir(exist_ok=True)
for n in ['live-trace.bin','display-returned.txt','race-replay.planar','live-rtg.chunky','rtg-status.bin']:(folder/n).unlink(missing_ok=True)
env=dict(os.environ,VK_TEST_FOLDER='Flyover'+mode,VK_CAPTURE_SECONDS='4,10,20,35,42,47,52,56')
args=[str(R/'.venv/bin/python'),'tools/run_aros_display.py',name]
if mode=='RTG':args+=['aros-030-rtg.fs-uae']
p=subprocess.Popen(args,cwd=R,env=env)
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
try:
 time.sleep(6)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 window=next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l);key('focus',window)
 time.sleep(34)
 key('down','Up');key('down','Left');time.sleep(2)
 key('up','Left');key('down','Right');time.sleep(2)
 key('up','Right');key('up','Up');key('down','Down');time.sleep(2)
 key('up','Down');time.sleep(3);key('key','Escape')
 p.wait(timeout=20)
 assert p.returncode==0 and (folder/'display-returned.txt').exists()
 print('Flyover wait, driving and Esc completed',flush=True)
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
