"""Capture a native executable or named startup sequence on isolated Xvfb.
Images are observations, not automatic visual pass/fail results.
"""
from pathlib import Path
import os, subprocess, time, sys, shutil
R = Path(__file__).resolve().parents[1]
E = R / 'emulation'
name = sys.argv[1]
config = E / (sys.argv[2] if len(sys.argv) > 2 else 'aros-030-visible.fs-uae')
test_dir = E / 'dh0' / os.environ.get('VK_TEST_FOLDER', 'Tests')
test_dir.mkdir(parents=True, exist_ok=True)
amiga_dir = 'DH0:' + str(test_dir.relative_to(E / 'dh0'))
returned = test_dir / 'display-returned.txt'
returned.unlink(missing_ok=True)
if (R / 'build' / name).exists():
    (test_dir / 'output.planar').unlink(missing_ok=True)
    if name in ('VK-Race-Replay', 'VK-Object-Fixture'):
        (test_dir / 'race-replay.planar').unlink(missing_ok=True)
    shutil.copyfile(R / 'build' / name, test_dir / name)
    (E / 'dh0/S/Startup-Sequence').write_text(
        f'CD RAM:\n"{amiga_dir}/{name}"\nEcho returned >"{amiga_dir}/display-returned.txt"\n')
else:
    shutil.copyfile(E / 'runtime' / f'Startup-Sequence.{name}', E / 'dh0/S/Startup-Sequence')
env = dict(os.environ, DISPLAY=':99', SDL_VIDEODRIVER='x11', SDL_VIDEO_X11_XRANDR=os.environ.get('VK_XRANDR','0'), ALSOFT_DRIVERS=os.environ.get('VK_AUDIO_DRIVER','null'),
           XDG_RUNTIME_DIR=str(E / 'runtime/xdg'),
           XDG_CACHE_HOME=str(E / 'runtime/cache'))
logs, procs = [], []
fifo = E / 'runtime/debugger-input.fifo'
if not fifo.exists(): os.mkfifo(fifo, 0o600)
control = open(fifo, 'r+b', buffering=0)
try:
    for args, logname in [
        ([str(E / 'root/usr/bin/Xvfb'), ':99', '-screen', '0', os.environ.get('VK_XVFB_SCREEN','1024x768x24'), '-nolisten', 'tcp', '-ac'], 'xvfb'),
        ([str(E / 'root/usr/bin/fs-uae'), str(config)], name),
    ]:
        log = (E / 'runtime' / f'{logname}.log').open('wb')
        logs.append(log)
        procs.append(subprocess.Popen(args, cwd=E, env=env, stdout=log, stderr=subprocess.STDOUT, stdin=control))
        time.sleep(1)
        assert procs[-1].poll() is None, f'{logname} exited; inspect its log'
    start = time.monotonic()
    for when in map(int, os.environ.get('VK_CAPTURE_SECONDS', '3,8,15,25,40,50').split(',')):
        if os.environ.get('VK_EARLY_RETURN') == '1':
            while time.monotonic() < start + when and not returned.exists():
                time.sleep(min(.2, max(0, start + when - time.monotonic())))
        else:
            time.sleep(max(0, start + when - time.monotonic()))
        dest = E / 'runtime' / f'{name}-{when:02}.png'
        subprocess.run(['import', '-window', 'root', str(dest)], env=env, check=True, timeout=10)
        print(f'{time.monotonic() - start:.1f}s: {dest}; returned={returned.exists()}', flush=True)
    shutil.copyfile(dest, E / 'runtime' / f'{name}.png')
finally:
    for p in reversed(procs):
        p.terminate()
        try:
            p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
    control.close()
    for log in logs:
        log.close()
    source = E / 'runtime/Cache/Logs/fs-uae.log.txt'
    if source.exists():
        shutil.copyfile(source, E / 'runtime' / f'{name}-uae.log')
