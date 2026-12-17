"""AROS five-lap race, normal clock/display/audio, diagnostic key replay only."""
import hashlib,json,os,signal,struct,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];mode='RTG' if '--rtg' in sys.argv else 'AGA'
name='VK-RaceTest-'+mode;folder=R/'emulation/dh0'/('DrivenRace'+mode)
folder.mkdir(exist_ok=True)
# These folders are dedicated to this reproducible test, not user save files.
for n in ['display-returned.txt','session-status.bin','music-status.bin','vk-records.0','vk-records.1']:
 (folder/n).unlink(missing_ok=True)
env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',
 VK_TEST_FOLDER=folder.name,VK_CAPTURE_SECONDS='5,15,30,60,90,120,145,152,160')
config='aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae'
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config],cwd=R,env=env)
started=time.monotonic()
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
def press(k):key('key',k);time.sleep(.25)
try:
 time.sleep(7)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 # Main: race -> track choice. Original menu defaults to track 1 / 125 cc.
 for _ in range(3):press('Down')
 press('Return');press('Left');press('Return')
 for _ in range(3):press('Up')
 press('Return');time.sleep(3);press('Return')
 print(mode,'race started',round(time.monotonic()-started,2),flush=True)
 # Keep the normal 50 Hz clock and presentation running through the entire race.
 while time.monotonic()-started<149:
  time.sleep(min(10,149-(time.monotonic()-started)))
 press('Escape');p.wait(timeout=25)
 assert p.returncode==0 and (folder/'display-returned.txt').exists()
 fields=struct.unpack('>8i',(folder/'session-status.bin').read_bytes())
 assert fields[:6]==(4,0,1,5,5230,0),fields
 music=struct.unpack('>8i',(folder/'music-status.bin').read_bytes())
 assert music==(1,2,2,17,1,0,6,0),music
 saved=(folder/'vk-records.0').read_bytes();assert len(saved)==88 and saved[:4]==b'VKR1'
 vals=struct.unpack('>18I',saved[8:80]);assert vals[7]==1039 and vals[13]==5230
 assert all(v==0xf0000 for i,v in enumerate(vals) if i not in [7,13])
 proof=dict(backend=mode,binary_sha256=hashlib.sha256((folder/name).read_bytes()).hexdigest(),
  session_status=fields,music_status=music,returned_to_DOS=True,
  saved_best_lap=vals[7],saved_total=vals[13],record_file_sha256=hashlib.sha256(saved).hexdigest(),
  scope='native diagnostic build, recorded key inputs only; normal 68030 clock/display/audio and DOS record save')
 (R/f'analysis/driven-race-{mode.lower()}-native.json').write_text(json.dumps(proof,indent=2)+'\n')
 print(proof,flush=True)
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
