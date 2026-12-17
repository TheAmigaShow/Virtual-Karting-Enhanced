"""Native drive, F8 off/on, 1/2 sampling and Esc smoke tests; sequential emulator."""
from pathlib import Path
import os,subprocess,time,json,shutil,struct,sys,hashlib
R=Path(__file__).resolve().parents[1];reports=json.loads((R/'analysis/mipmap-native-verification.json').read_text()) if '--rtg-only' in sys.argv else []
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
for name,height in [('VK-Mipmap-AGA',200),('VK-Mipmap-RTG-Test-200',200),('VK-Mipmap-RTG-Test-256',256)]:
 if '--rtg-only' in sys.argv and name=='VK-Mipmap-AGA':continue
 folder=R/'emulation/dh0/MipmapNative';folder.mkdir(exist_ok=True)
 for n in ['direct-status.bin','rtg-status.bin','display-returned.txt','vk-settings.0','vk-settings.1']:(folder/n).unlink(missing_ok=True)
 env=dict(os.environ,VK_CAPTURE_SECONDS='4,20,21,22,23,24,25,26,27,28,29,32',VK_TEST_FOLDER='MipmapNative',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
 p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,'aros-direct-full.fs-uae'],cwd=R,env=env)
 try:
  time.sleep(12)
  info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
  key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l));key('key','m')
  time.sleep(2);key('key','Return');time.sleep(4);key('key','Return');time.sleep(2)
  key('key','1');key('down','Up');time.sleep(2);key('key','F8');time.sleep(2)
  key('key','2');time.sleep(2);key('key','g');time.sleep(2);key('up','Up');key('key','Escape');p.wait(timeout=20)
 finally:
  if p.poll() is None:p.terminate();p.wait()
 assert (folder/'display-returned.txt').exists(),name
 out=R/'analysis/mipmap-native'/name;out.mkdir(parents=True,exist_ok=True)
 for n in ['direct-status.bin','rtg-status.bin','session-status.bin','live-trace.bin','display-returned.txt','live-rtg.chunky','race-replay.planar']:
  if (folder/n).exists():shutil.copyfile(folder/n,out/n)
 record={'build':name,'height':height,'Esc_returned_to_shell':True,'input_sequence':'drive;1;F8;2;G;Esc','screenshots':'emulation/runtime/'+name+'-{20..29,32}.png'}
 if 'RTG' in name:
  direct=struct.unpack('>3I',(folder/'direct-status.bin').read_bytes());status=struct.unpack('>2I',(folder/'rtg-status.bin').read_bytes())
  assert direct[:2]==(1,1) and direct[2]>0 and status==(0,320*height)
  record.update(direct_status=direct,rtg_status=status,requester_bypassed=True)
 record['sha256']=hashlib.sha256((folder/name).read_bytes()).hexdigest()
 reports=[r for r in reports if r['build']!=name];reports.append(record);(R/'analysis/mipmap-native-verification.json').write_text(json.dumps(reports,indent=2)+'\n');print('PASS',record,flush=True)
