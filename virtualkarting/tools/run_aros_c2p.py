"""Run native C2P test under FS-UAE/AROS; fail on absent/stale/wrong output.
Requires the project-local FS-UAE package extracted into emulation/root.
No commercial ROM or desktop session is required.
"""
from pathlib import Path
import subprocess,os,time,hashlib,json,shutil
R=Path(__file__).resolve().parents[1];E=R/'emulation';drive=E/'dh0';tests=drive/'Tests'
tests.mkdir(parents=True,exist_ok=True)
shutil.copyfile(R/'build/AROS-C2P-Test',tests/'AROS-C2P-Test')
(tests/'input.chunky').write_bytes((R/'analysis/track0.decoded.bin').read_bytes()[:64000])
(drive/'S/Startup-Sequence').write_text('Echo "AROS booted" >DH0:boot-ok.txt\nDH0:Tests/AROS-C2P-Test\nEcho "C2P test returned" >DH0:Tests/returned.txt\n')
expected=(R/'build/track0.c2p.planar').read_bytes();results=[]
for cpu in ['68030','68040','68060']:
 for name in ['output.planar','returned.txt']:(tests/name).unlink(missing_ok=True)
 run=E/'runtime'/f'cpu-{cpu}';run.mkdir(parents=True,exist_ok=True)
 config=E/f'aros-{cpu}-c2p.fs-uae'
 config.write_text(f'''[fs-uae]
base_dir = {run}
amiga_model = A1200
cpu = {cpu}
fpu = {'68882' if cpu=='68030' else cpu}
uae_mmu_model = 0
chip_memory = 2048
fast_memory = 8192
kickstart_file = internal
hard_drive_0 = {drive}
hard_drive_0_label = System
headless = 1
sound_output = none
joystick_port_0 = none
joystick_port_1 = none
''')
 env=dict(os.environ,ALSOFT_DRIVERS='null',XDG_RUNTIME_DIR=str(E/'runtime/xdg'),XDG_CACHE_HOME=str(E/'runtime/cache'))
 with (run/'launch.log').open('wb') as log:
  p=subprocess.Popen([str(E/'root/usr/bin/fs-uae'),str(config)],cwd=E,env=env,stdout=log,stderr=subprocess.STDOUT)
  try:
   deadline=time.monotonic()+25
   while time.monotonic()<deadline and p.poll() is None:
    if (tests/'returned.txt').exists():break
    time.sleep(0.2)
   assert (tests/'returned.txt').exists(),f'{cpu}: test did not return'
   actual=(tests/'output.planar').read_bytes();assert actual==expected,f'{cpu}: output differs'
   text=(run/'Cache/Logs/fs-uae.log.txt').read_text(errors='replace')
   assert f'CPU={cpu}' in text,f'{cpu}: emulator CPU configuration not confirmed'
   item={'cpu':cpu,'result':'PASS','bytes':len(actual),'sha256':hashlib.sha256(actual).hexdigest()};results.append(item)
   print(json.dumps(item),flush=True)
  finally:
   p.terminate()
   try:p.wait(timeout=2)
   except subprocess.TimeoutExpired:p.kill();p.wait()
(E/'aros-c2p-results.json').write_text(json.dumps(results,indent=2)+'\n')
