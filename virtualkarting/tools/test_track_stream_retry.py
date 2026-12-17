"""Sequential native flyover toggles, driving/sampling changes and Esc smoke tests."""
from pathlib import Path
import os,subprocess,time,json,shutil,struct,hashlib
R=Path(__file__).resolve().parents[1];reports=[]
config=os.environ.get('VK_FILTER_CONFIG','aros-track-4mb.fs-uae')
report_name=os.environ.get('VK_FILTER_REPORT','track-stream-retry')
def key(*args):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
for name,height in [('VK-TrackStream-AGA',200)]:
 folder=R/'emulation/dh0'/report_name;folder.mkdir(exist_ok=True)
 (folder/'VK-Tracks.dat').unlink(missing_ok=True)
 for n in ['direct-status.bin','rtg-status.bin','display-returned.txt','vk-settings.0','vk-settings.1','session-status.bin','live-trace.bin']:(folder/n).unlink(missing_ok=True)
 env=dict(os.environ,VK_CAPTURE_SECONDS='4,15,19,21,23,27,29,32,38',VK_TEST_FOLDER=report_name,VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
 p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config],cwd=R,env=env)
 try:
  time.sleep(12)
  info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
  key('focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l));key('key','m')
  time.sleep(2);key('key','Return');time.sleep(4)
  shutil.copyfile(R/'build/VK-Tracks.dat',folder/'VK-Tracks.dat');key('key','Return');time.sleep(2)
  key('key','F8');time.sleep(2);key('key','g');time.sleep(2);key('key','F8');time.sleep(2)
  key('key','Return');time.sleep(2);key('key','1');key('down','Up');time.sleep(2)
  key('key','2');time.sleep(2);key('up','Up');key('key','Escape');p.wait(timeout=20)
 finally:
  if p.poll() is None:p.terminate();p.wait()
 assert (folder/'display-returned.txt').exists(),name
 out=R/'analysis'/report_name/name;out.mkdir(parents=True,exist_ok=True)
 for n in ['direct-status.bin','rtg-status.bin','session-status.bin','live-trace.bin','display-returned.txt','live-rtg.chunky','race-replay.planar']:
  if (folder/n).exists():shutil.copyfile(folder/n,out/n)
 for n in [4,15,19,21,23,27,29,32,38]:shutil.copyfile(R/'emulation/runtime'/f'{name}-{n:02}.png',out/f'frame-{n:02}.png')
 assert (folder/'session-status.bin').exists(),name
 assert struct.unpack('>I',(folder/'live-trace.bin').read_bytes()[:4])[0]>0,name
 record={'build':name,'height':height,'config':config,'Esc_returned_to_shell':True,'input_sequence':'missing data error; install data; retry; flyover F8,G,F8; skip; drive;1;2;Esc','screenshots':str(out.relative_to(R))+'/frame-*.png','visual_review_pending':True}
 if 'RTG' in name:
  direct=struct.unpack('>3I',(folder/'direct-status.bin').read_bytes());status=struct.unpack('>2I',(folder/'rtg-status.bin').read_bytes())
  assert direct[:2]==(1,1) and direct[2]>0 and status==(0,320*height)
  record.update(direct_status=direct,rtg_status=status,requester_bypassed=True)
 shutil.copyfile(R/'emulation/runtime'/(name+'-uae.log'),out/'emulator-memory.log')
 record['sha256']=hashlib.sha256((folder/name).read_bytes()).hexdigest()
 reports.append(record);(R/'analysis'/(report_name+'-verification.json')).write_text(json.dumps(reports,indent=2)+'\n');print('PASS',record,flush=True)
