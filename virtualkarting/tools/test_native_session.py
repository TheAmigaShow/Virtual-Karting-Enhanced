"""Drive original artwork selections, new race, restart/menu, and Esc in AROS."""
import os,subprocess,time,signal,sys,json,struct,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];mode='RTG' if '--rtg' in sys.argv else 'AGA';name=os.environ.get('VK_BUILD_PREFIX','VK-Session')+'-'+mode
test_folder=os.environ.get('VK_TEST_FOLDER','Session'+mode)
folder=R/'emulation/dh0'/test_folder;folder.mkdir(exist_ok=True)
for n in ['live-trace.bin','display-returned.txt','race-replay.planar','live-rtg.chunky','rtg-status.bin','session-status.bin']:(folder/n).unlink(missing_ok=True)
env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',VK_TEST_FOLDER=test_folder,VK_CAPTURE_SECONDS='4,8,12,16,22,28,34')
args=[str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,os.environ.get('VK_SESSION_CONFIG','aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae')]
p=subprocess.Popen(args,cwd=R,env=env)
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
try:
 time.sleep(6)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 window=next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l);key('focus',window)
 key('key','Left');key('key','Return');time.sleep(3)
 key('key','Right');key('key','Return');time.sleep(3)
 time.sleep(4)
 key('key','Return');time.sleep(4)
 key('down','Up');key('down','Left');time.sleep(2)
 key('up','Left');key('down','Right');time.sleep(2)
 key('up','Right');key('up','Up');key('key','r');time.sleep(3)
 key('key','m');time.sleep(3)
 key('key','Escape');p.wait(timeout=20)
 assert p.returncode==0 and (folder/'display-returned.txt').exists(),'Esc did not return to DOS'
 assert (folder/'live-trace.bin').exists()
 fields=struct.unpack('>8i',(folder/'session-status.bin').read_bytes());assert fields[:3]==(1,2,0) and fields[5]==0 and fields[6]>0,fields
 report=dict(mode=mode,binary_sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),session_status=fields,actions='kart 100cc, expert track, flyover, skip, driving, restart, menu, Esc',returned_to_DOS=True)
 (R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','native-session')}-{mode.lower()}-smoke.json").write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
