"""Exercise actual AGA/RTG main/options, race and qualifying in native AROS."""
import os,subprocess,time,signal,sys,json,struct,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
mode='RTG' if '--rtg' in sys.argv else 'AGA';name='VK-Menus-'+mode
folder=R/'emulation/dh0'/('Menus'+mode);folder.mkdir(exist_ok=True)
for n in ['live-trace.bin','display-returned.txt','session-status.bin','rtg-status.bin','menu-status.bin']:
 (folder/n).unlink(missing_ok=True)
env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',
 VK_TEST_FOLDER='Menus'+mode,VK_CAPTURE_SECONDS='4,10,17,23,30,37,43,49,56,63')
config='aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae'
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config],cwd=R,env=env)
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
def press(k):key('key',k);time.sleep(.2)
try:
 time.sleep(6)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 press('Right');press('Return');press('Left');press('Return') # Kart 100, main.
 press('Right');press('Right');press('Return');press('Right');press('Return') # Expert.
 press('Left');press('Left');press('Left');press('Return') # Race + flyover.
 time.sleep(4);press('Return');time.sleep(4)
 key('down','Up');key('down','Left');time.sleep(3);key('up','Left');key('up','Up')
 press('r');time.sleep(2);press('m')
 press('Right');press('Right');press('Return') # Options.
 press('Right');press('Down');press('Right') # 2D, manual.
 time.sleep(3);press('Down');press('Return') # Back to main.
 press('Left');press('Left');press('Left');press('Return') # Qualifying.
 time.sleep(3);press('Return');time.sleep(4)
 key('down','Up');time.sleep(2);press('x');time.sleep(2);press('z');key('up','Up')
 time.sleep(3);press('Return') # Qualifying results.
 time.sleep(4);press('m');time.sleep(2);press('Escape')
 p.wait(timeout=35)
 assert p.returncode==0 and (folder/'display-returned.txt').exists(),'Esc did not return to DOS'
 fields=struct.unpack('>8i',(folder/'session-status.bin').read_bytes())
 assert fields[:3]==(0,2,0) and fields[5]==0 and fields[6]>0,fields
 menus=struct.unpack('>8i',(folder/'menu-status.bin').read_bytes())
 assert menus[1:4]==(0,1,1) and menus[5]==3,menus
 trace_data=(folder/'live-trace.bin').read_bytes()
 assert len(trace_data)>4
 report=dict(mode=mode,binary_sha256=hashlib.sha256((folder/name).read_bytes()).hexdigest(),
  session_status=fields,menu_status=menus,returned_to_DOS=True,actions='main menu; 100cc expert; race flyover, skip, driving, R, M; options 2D/manual; qualifying, Z/X, results, main, Esc',
  trace_frames=struct.unpack_from('>I',trace_data)[0])
 (R/f'analysis/menus-{mode.lower()}-smoke.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report,flush=True)
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
