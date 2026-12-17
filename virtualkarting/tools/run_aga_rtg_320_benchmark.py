from pathlib import Path
import subprocess,os,shutil,struct
R=Path(__file__).resolve().parents[1];D=R/'analysis/aga-rtg-320-bench';D.mkdir(exist_ok=True)
for mode,repeat in [('AGA',1),('RTG',1),('RTG',2),('AGA',2)]:
 if (D/f'{mode.lower()}-{repeat}-benchmark-320.bin').exists():continue
 folder=R/'emulation/dh0/Compare320';folder.mkdir(exist_ok=True)
 for f in ['benchmark-320.bin','live-trace.bin','race-replay.planar','live-rtg.chunky']:(folder/f).unlink(missing_ok=True)
 env=dict(os.environ,VK_CAPTURE_SECONDS='30',VK_TEST_FOLDER='Compare320',VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
 subprocess.run([str(R/'.venv/bin/python'),'tools/run_aros_display.py',f'VK-Compare-{mode}-320','aros-runtime-rtg.fs-uae'],cwd=R,env=env,check=True)
 assert (folder/'display-returned.txt').exists()
 b=(folder/'benchmark-320.bin').read_bytes();assert len(b)==296 and b[:4]==b'VKB4'
 frame='race-replay.planar' if mode=='AGA' else 'live-rtg.chunky'
 assert len((folder/frame).read_bytes())==64000
 for f in ['benchmark-320.bin','live-trace.bin',frame]:shutil.copyfile(folder/f,D/f'{mode.lower()}-{repeat}-{f}')
 print('PASS',mode,repeat,flush=True)
