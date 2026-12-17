"""Deliver actual key events to the isolated AROS native race test and quit."""
import os,subprocess,time,sys,signal
from pathlib import Path
R=Path(__file__).resolve().parents[1]
mode='RTG' if '--rtg' in sys.argv else 'AGA'
folder=R/f'emulation/dh0/Live{mode}'
folder.mkdir(exist_ok=True)
for name in ('live-trace.bin','race-replay.planar','display-returned.txt','rtg-status.bin','live-rtg.chunky'):(folder/name).unlink(missing_ok=True)
env=dict(os.environ,VK_TEST_FOLDER='Live'+mode,VK_CAPTURE_SECONDS='4,7,10,13,17,21,26')
args=[str(R/'.venv/bin/python'),'tools/run_aros_display.py','VK-Live-'+mode]
if mode=='RTG':args.append('aros-030-rtg.fs-uae')
p=subprocess.Popen(args,cwd=R,env=env)
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
try:
 time.sleep(6)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 window=next(line.split()[0] for line in info.splitlines() if 'FS-UAE' in line)
 key('focus',window)
 if mode=='RTG':
  key('move','512','384');key('click','1');key('relative','60','30')
 key('down','Up');key('down','Left');time.sleep(3)
 key('up','Left');key('down','Right');time.sleep(3)
 key('up','Right');key('up','Up');key('down','Down');time.sleep(3)
 key('up','Down');key('key','Tab');time.sleep(2)
 key('key','Tab');time.sleep(2)
 key('key','Escape')
 p.wait(timeout=40)
 assert p.returncode==0
 assert (folder/'display-returned.txt').exists(),'Escape did not return to DOS'
 assert (folder/'live-trace.bin').exists(),'No native input trace'
 print('Native input sequence and Escape completed',flush=True)
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
