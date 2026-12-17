"""Consolidate the exact latest delivered games into one self-contained drawer."""
from pathlib import Path
import hashlib
import json
import stat
import zipfile

R = Path(__file__).resolve().parents[1]
sha = lambda data: hashlib.sha256(data).hexdigest()
source = R / 'build/VirtualKarting-Mipmap-AGA-RTG-Prototype.zip'
record = json.loads((R / 'analysis/mipmap-package.json').read_text())
assert sha(source.read_bytes()) == record['sha256']
root = 'VirtualKarting-Latest'
folder = R / 'build' / root
archive = R / 'build' / (root + '.zip')
assert not folder.exists(), 'Preserve or move the existing Latest drawer before repackaging.'

readme = '''Virtual Karting Enhanced - Latest
11 December 2026 - latest development build, STRONGER ground filter

START HERE
Extract this whole drawer anywhere on your Amiga drive. Double-click:
  VirtualKarting-AGA  - AGA display, 68030 or later.
  VirtualKarting-RTG  - RTG display, with a screen-mode requester.

Keep every supplied file together. The two VK-Intro files are the games
used by the icons; their internal filenames do not mean they are old builds.
All game artwork, tracks and music are included in these executables.
No older download, WHDLoad installation or DH0: root files are needed.

This is the complete latest combination: title/credits/OTM screens, music,
driving, menus, records, 1x1/2x2 rendering and cockpit ground mipmaps in both
versions; variable-resolution and direct-buffer rendering in RTG.
The saved earlier milestones are retained separately for rollback.

CONTROLS
  Arrow keys       Drive / navigate menus
  Return or Space  Confirm / skip flyover / end qualifying
  Z / X            Gear down / up with manual gears
  1 / 2            Full-resolution / solid 2x2 sampling
  F8 or G          Toggle distant cockpit ground filtering (starts ON)
                   Brief GROUND FILTER ON/OFF message confirms the change
  M                Main menu
  R                Restart (restore defaults when in Options)
  Tab              PAL/NTSC on AGA
  Esc              Quit to Workbench

A standard joystick/controller uses Amiga port 2. Primary fire accelerates
or confirms; Down or second fire brakes. Keyboard arrows also work.

DISPLAY AND REQUIREMENTS
Both games require a 68030 or later and Amiga custom chips for audio.
AGA requires AGA hardware/emulation. RTG requires graphics.library v40,
asl.library v38 or newer, an installed RTG driver and indexed 8-bit modes.
P96 and CyberGraphX paths are included; unsupported direct mappings use the
buffered fallback. 16/24/32-bit screen formats are not supported here.
32 MB Fast RAM is recommended for higher RTG resolutions. The mipmaps add
480 KiB of texture storage. Your emulator/ROM/OS/RTG driver are not included.

This stronger revision selects half/quarter-size textures at 1/2 texels per
sample, instead of the previous 2/4. More distant ground receives filtering,
using the same texture memory. F8/G OFF restores unfiltered ground.
The mipmap band follows projection and resolution, not fixed screen rows.
HUD/player artwork remains unscaled at 320x200/240/256. Higher modes retain
scaled artwork, wider gameplay and proportional menus with black borders.
F8/G is an optional quality/performance comparison and is not saved.
Use G if your keyboard or emulator intercepts F8. The filter changes cockpit
ground near the horizon; menus, overhead view and flyovers are unaffected.

SAVES
Settings and records are stored beside the games. With both versions in
this drawer, they share those files. To retain your current settings/records,
copy vk-settings.0, vk-settings.1, vk-records.0 and vk-records.1 from your
chosen previous game drawer into this one before launching, if present.
Diagnostic .bin files may also appear here after quitting.
No personal saves or test settings are supplied in this package.

VALIDATION STATUS
This revision strengthens ground filtering; F8/G keeps the visible confirmation.
CPU and paired AROS benchmark checks cover both backends and sampling modes.
The unchanged driving, toggle and Esc paths were verified in the previous
feedback revision. Native P96 and full requester-to-race validation remain
outstanding.
This is a development build; the mipmap and direct RTG work remain experimental.
'''

payload = {root + '/ReadMe.txt': readme.encode('ascii')}
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    original = 'VirtualKarting-Mipmap-Prototype/'
    payload[root + '.info'] = z.read(original[:-1] + '.info')
    for backend in ['AGA', 'RTG']:
        for name in [f'VirtualKarting-{backend}', f'VirtualKarting-{backend}.info',
                     f'VK-Intro-{backend}']:
            old = original + backend + '/' + name
            data = z.read(old)
            assert sha(data) == record['files'][old]
            payload[root + '/' + name] = data
        launcher = payload[root + '/VirtualKarting-' + backend]
        assert ('PROGDIR:VK-Intro-' + backend).encode() + b'\0' in launcher
assert len(payload) == 8

folder.mkdir()
for name, data in payload.items():
    path = R / 'build' / name
    path.write_bytes(data)
    path.chmod(0o644 if name.endswith(('.info', '.txt')) else 0o755)
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, 9) as z:
    for name, data in payload.items():
        info = zipfile.ZipInfo(name, (2026, 12, 11, 0, 0, 0))
        info.create_system = 3
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = (stat.S_IFREG | (0o644 if name.endswith(('.info', '.txt')) else 0o755)) << 16
        z.writestr(info, data)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and set(z.namelist()) == set(payload)
    for name, data in payload.items():
        assert z.read(name) == data == (R / 'build' / name).read_bytes()
result = {
    'date': '2026-12-11', 'archive': str(archive.relative_to(R)),
    'folder': str(folder.relative_to(R)), 'bytes': archive.stat().st_size,
    'sha256': sha(archive.read_bytes()), 'source_archive': str(source.relative_to(R)),
    'source_sha256': record['sha256'], 'game_code_changed': False,
    'runtime_only': True, 'personal_saves_included': False,
    'files': {name: sha(data) for name, data in payload.items()},
}
(R / 'analysis/latest-package.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k != 'files'}, indent=2))
