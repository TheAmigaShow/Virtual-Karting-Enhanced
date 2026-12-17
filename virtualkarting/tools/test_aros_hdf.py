"""Boot a copy of the actual release hardfile; no host-directory drives."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import struct
import subprocess
import time

R = Path(__file__).resolve().parents[1]
E = R / 'emulation'
out = E / 'runtime/hdf-test'
out.mkdir(exist_ok=True)
source = R / 'build/VirtualKarting-AROS.hdf'
disk = out / source.name
shutil.copyfile(source, disk)
config = out / 'hdf.fs-uae'
s = (E / 'aros-030-visible.fs-uae').read_text()
s = s.replace(str(E / 'dh0'), str(disk))
s += '\nhard_drive_0_boot_priority = 10\nfloppy_drive_volume = 0\n'
config.write_text(s)
env = dict(os.environ, DISPLAY=':99', SDL_VIDEODRIVER='x11',
           SDL_VIDEO_X11_XRANDR='1', ALSOFT_DRIVERS='null',
           LD_PRELOAD=str(R / 'build/sdl_video_init_workaround.so'),
           XDG_RUNTIME_DIR=str(E / 'runtime/xdg'),
           XDG_CACHE_HOME=str(E / 'runtime/cache'))
processes, logs = [], []
def key(*args):
    subprocess.run([str(R / '.venv/bin/python'), str(R / 'tools/emulator_input.py'), *args],
                   check=True, env=env)
def capture(name):
    subprocess.run(['import', '-window', 'root', str(out / (name+'.png'))],
                   check=True, env=env, timeout=10)
    print(name, flush=True)
try:
    for args, name in [([str(E / 'root/usr/bin/Xvfb'), ':99', '-screen', '0',
                        '1024x768x24', '-nolisten', 'tcp', '-ac'], 'xvfb'),
                       ([str(E / 'root/usr/bin/fs-uae'), str(config)], 'fs-uae')]:
        log = (out / (name+'.log')).open('wb'); logs.append(log)
        p = subprocess.Popen(args, cwd=E, env=env, stdout=log, stderr=subprocess.STDOUT)
        processes.append(p); time.sleep(1)
        assert p.poll() is None, name
    time.sleep(9)
    info = subprocess.check_output(['xwininfo', '-root', '-tree'], env=env, text=True)
    key('focus', next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l))
    capture('01-boot-menu')
    key('key', 'Return'); time.sleep(4); capture('02-flyover')
    key('key', 'Return'); time.sleep(5)
    key('down', 'Up'); time.sleep(4); key('up', 'Up'); capture('03-driving')
    key('key', 'Escape'); time.sleep(7); capture('04-quit-shell')
finally:
    for p in reversed(processes):
        p.terminate()
        try: p.wait(timeout=3)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
    for log in logs: log.close()

xdf = R / '.venv/bin/xdftool'
def extract(name):
    dest = out / name
    subprocess.run([str(xdf), str(disk), 'read', 'VirtualKarting/'+name, str(dest)], check=True)
    return dest.read_bytes()
session = struct.unpack('>8i', extract('session-status.bin'))
# This test quits directly from the live phase, first track, default 125cc.
assert session[0:3] == (3, 1, 1) and session[5] == 0, session
trace = extract('live-trace.bin')
frames = struct.unpack_from('>I', trace)[0]
assert frames > 50 and len(trace) == 4+44*frames
music = struct.unpack('>8i', extract('music-status.bin'))
assert music == (1, 2, 2, 17, 1, 0, 6, 0), music
fsck = subprocess.check_output([str(xdf), str(disk), 'fsck'], text=True)
assert 'Filesystem is clean' in fsck, fsck
report = dict(image_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
              emulator='FS-UAE internal AROS ROM, A1200/68030, 2MB Chip/8MB Fast',
              booted_from_hdf_only=True, native_session_status=session,
              native_music_status=music, trace_frames=frames,
              filesystem_clean_after_game_writes=True,
              screenshots=str(out.relative_to(R)),
              scope='AGA autoboot, race/flyover, driving, Esc; device-specific Amigo test pending')
(R / 'analysis/hdf-native-verification.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report, indent=2))
