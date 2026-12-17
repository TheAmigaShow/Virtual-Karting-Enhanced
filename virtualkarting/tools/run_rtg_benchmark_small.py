from pathlib import Path
import os,subprocess,shutil,struct
R=Path(__file__).resolve().parents[1];dest=R/'analysis/rtg-benchmark-small'
dest.mkdir(exist_ok=True)
for label,n in [('200',1),('240',1),('256',1),('256',2),('240',2),('200',2)]:
 folder=R/'emulation/dh0'/('BenchSmall'+label);folder.mkdir(exist_ok=True)
 for f in ['benchmark-256.bin','live-trace.bin','rtg-status.bin']:(folder/f).unlink(missing_ok=True)
 env=dict(os.environ,VK_CAPTURE_SECONDS='25',VK_TEST_FOLDER='BenchSmall'+label,VK_XRANDR='1',LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'))
 subprocess.run([str(R/'.venv/bin/python'),'tools/run_aros_display.py','VK-BenchSmall-'+label,'aros-runtime-rtg.fs-uae'],cwd=R,env=env,check=True)
 data=(folder/'benchmark-256.bin').read_bytes();assert data[:4]==b'VKB4' and len(data)==296
 assert (folder/'display-returned.txt').exists()
 assert struct.unpack_from('>I',(folder/'rtg-status.bin').read_bytes())[0]==0
 shutil.copyfile(folder/'benchmark-256.bin',dest/f'{label.lower()}-{n}.bin')
 shutil.copyfile(folder/'live-trace.bin',dest/f'{label.lower()}-{n}-trace.bin')
 print('Completed',label,n,flush=True)
