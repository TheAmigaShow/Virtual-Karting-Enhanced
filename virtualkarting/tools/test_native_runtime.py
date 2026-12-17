"""AROS icon.library and CLI/non-CLI WBStartup launch smoke tests."""
from pathlib import Path
import hashlib,json,os,shutil,signal,struct,subprocess,time,sys
R=Path(__file__).resolve().parents[1]
reports=[]
for mode in (sys.argv[1:] or ['AGA','RTG']):
 folder=R/'emulation/dh0'/('Friend Test '+mode);folder.mkdir(exist_ok=True)
 for name in ['VirtualKarting-'+mode,'VirtualKarting-'+mode+'.info','VK-Intro-'+mode]:shutil.copyfile(R/'build'/name,folder/name)
 for name in ['launcher-test.bin','display-returned.txt','session-status.bin','vk-settings.0','vk-settings.1']:(folder/name).unlink(missing_ok=True)
 env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',VK_TEST_FOLDER=folder.name,VK_CAPTURE_SECONDS='4,7,12,17,22,30')
 p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py','VK-Launcher-Test-'+mode,'aros-runtime-'+mode.lower()+'.fs-uae'],cwd=R,env=env)
 try:
  for stage in [1,2]:
   deadline=time.monotonic()+35
   while time.monotonic()<deadline:
    f=folder/'launcher-test.bin'
    actual=struct.unpack('>i',f.read_bytes()[:4])[0] if f.exists() and f.stat().st_size>=4 else 0
    assert actual!=-1,(mode,'native harness failed',stage)
    if actual==stage:break
    time.sleep(.2)
   else:raise AssertionError((mode,'stage timeout',stage,actual))
   time.sleep(5)
   windows=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
   window=next(l.split()[0] for l in windows.splitlines() if 'FS-UAE' in l)
   subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','focus',window],check=True)
   if stage==1:
    subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','key','2'],check=True);time.sleep(.5)
   subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','key','Escape'],check=True)
  p.wait(timeout=40)
  assert p.returncode==0
  assert struct.unpack('>i',(folder/'launcher-test.bin').read_bytes()[:4])[0]==3
  assert (folder/'display-returned.txt').exists()
  session=struct.unpack('>8i',(folder/'session-status.bin').read_bytes());assert session[0] in [0,6,8]
  assert struct.unpack_from('>5I',(folder/'vk-settings.0').read_bytes(),12)==(1,1,0,0,1)
  evidence=R/'analysis/runtime-native'/mode;evidence.mkdir(parents=True,exist_ok=True)
  for n in ['launcher-test.bin','display-returned.txt','session-status.bin','vk-settings.0']:
   shutil.copyfile(folder/n,evidence/n)
  for t in [4,7,12,17,22,30]:shutil.copyfile(R/f'emulation/runtime/VK-Launcher-Test-{mode}-{t:02}.png',evidence/f'{t:02}.png')
  report=dict(backend=mode,launcher_sha256=hashlib.sha256((folder/('VirtualKarting-'+mode)).read_bytes()).hexdigest(),game_sha256=hashlib.sha256((folder/('VK-Intro-'+mode)).read_bytes()).hexdigest(),icon_sha256=hashlib.sha256((folder/('VirtualKarting-'+mode+'.info')).read_bytes()).hexdigest(),native_icon_library=True,CLI_launch=True,non_CLI_WBStartup_launch=True,WBStartup_replied_after_exit=True,escaped_both_launches=True,settings_saved=True,local_folder_with_spaces=True,fast_ram='8 MB Z2 + 16 MB Z3')
  reports.append(report);print(report,flush=True)
 finally:
  if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
(R/'analysis/runtime-native-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
