"""Allow the original race timeout to end naturally in native AROS AGA."""
import os,subprocess,time,signal,struct,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];folder=R/'emulation/dh0/SessionAGA';folder.mkdir(exist_ok=True)
for n in ['session-status.bin','display-returned.txt']:(folder/n).unlink(missing_ok=True)
env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',VK_TEST_FOLDER='SessionAGA',VK_CAPTURE_SECONDS='4,10,25,45,65,78,83,90')
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py','VK-Session-AGA'],cwd=R,env=env)
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
try:
 time.sleep(6);info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True);window=next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l);key('focus',window)
 key('key','Return');time.sleep(1);key('key','Return');time.sleep(2);key('key','Return')
 # No acceleration. Original countdown/time allowance and off-track rules apply.
 for _ in range(7):time.sleep(10)
 key('key','Escape');p.wait(timeout=20)
 assert p.returncode==0 and (folder/'display-returned.txt').exists()
 fields=struct.unpack('>8i',(folder/'session-status.bin').read_bytes());assert fields[0]==4,fields
 report=dict(mode='AGA',natural_end=True,returned_to_DOS=True,phase=fields[0],track=fields[1],cc=125 if fields[2] else 100,lap_index=fields[3],race_ticks=fields[4],audio_open_result=fields[5],audio_updates=fields[6],effects=fields[7])
 (R/'analysis/native-session-aga-timeout.json').write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
