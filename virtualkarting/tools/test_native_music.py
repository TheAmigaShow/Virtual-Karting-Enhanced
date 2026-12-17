"""Capture all five original songs and music/SFX ownership transitions in AROS."""
import os,subprocess,time,signal,sys,json,struct,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];mode='RTG' if '--rtg' in sys.argv else 'AGA'
name='VK-Music-'+mode;folder=R/'emulation/dh0'/('Music'+mode);folder.mkdir(exist_ok=True)
for n in ['display-returned.txt','session-status.bin','music-status.bin']:(folder/n).unlink(missing_ok=True)
config=R/'emulation'/f'aros-music-{mode.lower()}.fs-uae'
base=R/'emulation'/('aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae')
config.write_text(base.read_text()+'\nfloppy_drive_volume = 0\nfloppy_drive_volume_empty = 0\n')
wave=R/f'analysis/music-{mode.lower()}.wav'
alconf=R/f'emulation/runtime/music-{mode.lower()}-capture.conf'
alconf.write_text('[general]\ndrivers = wave\n[wave]\nfile = '+str(wave)+'\n')
wave.unlink(missing_ok=True)
env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',
 VK_TEST_FOLDER='Music'+mode,VK_CAPTURE_SECONDS='4,9,15,22,28,35,42,46,52,58,64',
 VK_AUDIO_DRIVER='wave',ALSOFT_CONF=str(alconf))
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config.name],cwd=R,env=env)
started=time.monotonic();events=[]
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
def press(k,label):key('key',k);events.append((label,round(time.monotonic()-started,3)))
try:
 time.sleep(7)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 time.sleep(3);press('Return','race_flyover')
 time.sleep(6);press('Return','race_driving')
 key('down','Up');time.sleep(6);key('up','Up');press('m','menu_1')
 time.sleep(6);press('Left','select_qualify');time.sleep(.3);press('Return','qualify_flyover')
 time.sleep(7);press('Return','qualify_driving');key('down','Up')
 time.sleep(6);key('up','Up');press('Return','results_silent')
 time.sleep(4);press('m','menu_2')
 if mode=='AGA':time.sleep(2);press('Tab','NTSC_display');time.sleep(2);press('Tab','PAL_display')
 else:time.sleep(4)
 time.sleep(4);press('Escape','quit')
 p.wait(timeout=25)
 assert p.returncode==0 and (folder/'display-returned.txt').exists()
 status=struct.unpack('>8i',(folder/'music-status.bin').read_bytes())
 assert status==(1,5,5,31,3,0,6,0),status
 session=struct.unpack('>8i',(folder/'session-status.bin').read_bytes())
 assert session[0]==0 and session[5]==0 and session[6]>0,session
 report=dict(mode=mode,binary_sha256=hashlib.sha256((folder/name).read_bytes()).hexdigest(),
  returned_to_DOS=True,music_status=status,session_status=session,events=events,
  music_scope='all five original modules; music in menus/flyovers, effects during driving, silent results/exit',
  frame_pacing='CIA music timing independent of display; AGA Tab exercised' if mode=='AGA' else 'CIA music timing independent of display',
  wave=str(wave.relative_to(R)))
 (R/f'analysis/music-{mode.lower()}-smoke.json').write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
