"""Exercise emulated Amiga-port joystick input, not the game's keyboard arrows."""
import os,subprocess,time,signal,sys,json,struct,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];mode='RTG' if '--rtg' in sys.argv else 'AGA'
name=os.environ.get('VK_BUILD_PREFIX','VK-Resolution')+'-'+mode;folder=R/'emulation/dh0'/('Resolution'+mode);folder.mkdir(exist_ok=True)
for n in ['display-returned.txt','session-status.bin','joystick-status.bin','live-trace.bin']:(folder/n).unlink(missing_ok=True)
base=R/'emulation'/('aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae')
config=R/'emulation'/f'aros-resolution-{mode.lower()}.fs-uae'
s=base.read_text().replace('joystick_port_1 = none','joystick_port_1 = keyboard')
s+='\nkeyboard_key_up = action_key_cursor_up\njoystick_port_1_mode = joystick\nfloppy_drive_volume = 0\nfloppy_drive_volume_empty = 0\n'
for key,action in [('f5','up'),('f6','down'),('f7','left'),('f8','right'),('f9','fire_button'),('f10','2nd_button')]:s+=f'keyboard_key_{key} = action_joy_1_{action}\n'
config.write_text(s)
env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',VK_TEST_FOLDER=folder.name,VK_CAPTURE_SECONDS='5,10,17,23,29,35,42,48')
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config.name],cwd=R,env=env)
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
def press(k):key('key',k);time.sleep(.4)
try:
 time.sleep(7);info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
 press('F9');press('2');time.sleep(3);press('F9');press('1');press('2') # Fire enters race and skips flyover.
 key('down','F9');time.sleep(6)
 key('down','F7');time.sleep(.4);key('up','F7')
 key('down','F8');time.sleep(.5);key('up','F8');key('up','F9')
 key('down','F6');time.sleep(.8);key('up','F6')
 key('down','F10');time.sleep(.8);key('up','F10')
 key('down','F5');time.sleep(.8);key('up','F5')
 # Mixed sources: releasing the keyboard must not release the stick.
 key('down','Up');key('down','F7');time.sleep(.4);key('up','Up');time.sleep(.4);key('up','F7')
 if mode=='AGA':press('Tab');press('Tab')
 press('m');press('F6');press('F9');press('F7');press('F9');press('F10')
 time.sleep(2);press('Escape');p.wait(timeout=25)
 assert p.returncode==0 and (folder/'display-returned.txt').exists()
 joy=struct.unpack('>8i',(folder/'joystick-status.bin').read_bytes()[:32])
 assert joy[0]==1 and joy[1]>0 and joy[2]>=6 and joy[3]&0xc0000f==0xc0000f and joy[4:]==(0,0,0,0),joy
 session=struct.unpack('>8i',(folder/'session-status.bin').read_bytes())
 assert session[0]==0 and session[1]==1 and session[2]==0 and session[5]==0,session
 trace=(folder/'live-trace.bin').read_bytes();count=struct.unpack_from('>I',trace)[0]
 assert len(trace)==4+count*44 and count>50
 rows=[trace[4+i*44:4+(i+1)*44] for i in range(count)]
 flags={row[20:24] for row in rows}
 assert {bytes([255,0,255,0]),bytes([255,0,0,255]),bytes([0,255,0,0]),bytes([0,0,255,0]),bytes(4)}<=flags
 steering=[struct.unpack_from('>i',row,24)[0] for row in rows]
 assert min(steering)<0<max(steering)
 music=struct.unpack('>8i',(folder/'music-status.bin').read_bytes())
 assert music==(1,3,3,19,2,0,6,0),music
 report=dict(backend=mode,binary_sha256=hashlib.sha256((folder/name).read_bytes()).hexdigest(),
  joystick_status=joy,session_status=session,music_status=music,returned_to_DOS=True,
  trace_frames=count,held_states=[list(v) for v in sorted(flags)],steering_range=[min(steering),max(steering)],
  scope='FS-UAE keyboard mapped to Amiga joystick port 2; OS-reserved standard port reads, menus/driving and clean exit')
 (R/f'analysis/resolution-{mode.lower()}-native.json').write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
