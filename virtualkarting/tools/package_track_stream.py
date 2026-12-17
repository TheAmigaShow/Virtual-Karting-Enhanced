"""Package both games plus the exact shared data file; keep the RAMUpdate baseline."""
from pathlib import Path
import zipfile,json,hashlib,shutil,stat
R=Path(__file__).resolve().parents[1];W=R/'work/track-stream';sha=lambda b:hashlib.sha256(b).hexdigest()
source=R/'build/VirtualKarting-RAMUpdate.zip';assert sha(source.read_bytes())=='184736535314c771847b67b976d768730ef6453cc6d176adae26214c3032c0bd'
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None
 base={n.split('/',1)[1]:z.read(n) for n in z.namelist() if '/' in n};drawer=z.read('VirtualKarting-RAMUpdate.info')
build=json.loads((R/'analysis/track-stream-build.json').read_text());checks=json.loads((R/'analysis/track-stream-loader-verification.json').read_text());assert len(checks)==2
native=json.loads((R/'analysis/track-stream-native-verification.json').read_text());assert len(native)==2 and all(x['Esc_returned_to_shell'] and not x['visual_review_pending'] for x in native)
retry=json.loads((R/'analysis/track-stream-retry-verification.json').read_text());assert len(retry)==1 and not retry[0]['visual_review_pending']
comp=json.loads((R/'analysis/track-stream-native-comparison.json').read_text());assert len(comp)==3 and all(x['mipmap-frames.bin']['identical'] and x['frames_per_variant']==60 for x in comp)
for backend in ['AGA','RTG']:
 b=(R/'build'/build[backend]['name']).read_bytes();assert sha(b)==build[backend]['sha256']==next(x['sha256'] for x in checks if x['backend']==backend);assert b'DH0:DirectLibs/' not in b;base['VK-Intro-'+backend]=b
base['VK-Tracks.dat']=(R/'build/VK-Tracks.dat').read_bytes();assert sha(base['VK-Tracks.dat'])==build['data']['sha256']
base['ReadMe.txt']=b'''Virtual Karting Enhanced - Latest
11 December 2026 - CURRENT TRACK LOADING

START HERE
Extract this complete drawer anywhere on your Amiga drive. Double-click:
  VirtualKarting-AGA  - AGA display, 68030 or later.
  VirtualKarting-RTG  - RTG display, with a screen-mode requester.

IMPORTANT: keep VK-Tracks.dat beside BOTH VK-Intro game payloads.
The supplied data file is required by this version and is shared by AGA/RTG.
Do not mix executables and data files from different releases. A missing or
invalid file leaves the game at the menu with an error; restore the supplied
file and select Race/Qualify again to retry. No reinstall is needed.

The VK-Intro filenames do not mean these are old versions. Includes original
artwork, tracks, music, title/credits/OTM, menus, driving, records, 1x1/2x2,
ground filtering, and RTG variable-resolution/direct-buffer rendering.
No source, older download, WHDLoad installation or DH0: root files needed.
Earlier accepted builds are preserved separately.

CONTROLS
  Arrow keys       Drive / navigate menus
  Return or Space  Confirm / skip flyover / end qualifying
  Z / X            Gear down / up with manual gears
  1 / 2            Full-resolution / solid 2x2 sampling
  F8 or G          Cycle ground filter: Off -> Strong -> Extra -> Off
                   Starts at Extra; brief FILTER OFF/STRONG/EXTRA message
  M                Main menu
  R                Restart (restore defaults when in Options)
  Tab              PAL/NTSC on AGA
  Esc              Quit to Workbench

Joystick/controller: Amiga port 2. Primary fire accelerates or confirms;
Down or second fire brakes. Use G if the emulator intercepts F8.

MEMORY UPDATE
Only the selected track, its four mip levels and the selected class's AI/route
resources are loaded, directly into existing game storage and one mip buffer.
Loading and integrity checks happen before the flyover. No track-file access
or new allocation happens in rendering. Restarting the current session reuses
its loaded data. The reduced 431 KiB flyover backup is retained.

Net additional saving: 2,442,824 bytes (2.33 MiB) per game versus RAMUpdate.
Loaded executable allocations: AGA 3.82 MiB, RTG 3.78 MiB, before OS, audio
and dynamic display/artwork allocations. Images, controls, music, filters and
race behaviour are unchanged. Keep the data file on your game drive; placing
it on a RAM disk would use additional system memory.

FILTER SETTINGS
Extra retains the stronger 8x8/16x16 levels and the extended filtering band.
Coverage follows camera and resolution. Strong preserves the earlier cockpit
filter; Off is unfiltered. Both strengths apply during the opening flyover.
Only the current track's 170 KiB mip set is resident. Sampling still uses one
texture lookup per pixel/sample. The setting is not saved between launches.
RTG retains the faster object path at every supported resolution.

DISPLAY AND REQUIREMENTS
68030 or later; Amiga custom chips for audio. AGA needs AGA hardware/emulation.
RTG needs graphics.library v40, asl.library v38+, an RTG driver and indexed
8-bit modes. P96 and CyberGraphX paths are included; unsupported direct
mappings use the buffered fallback. No 16/24/32-bit modes in this build.
Lowest tested system RAM: 2 MB Chip + 4 MB Fast, on clean AROS startup, with
AGA 320x200 and direct CGX 320x256 (flyover, driving and quit). Allow 8 MB or
more Fast RAM for Workbench/driver headroom; 32 MB is recommended for high RTG
resolutions. This is a tested configuration, not an exhaustive minimum.
The RTG test used 16 MB separate graphics RAM; its minimum is unverified.
Your emulator, ROM, OS and RTG driver are not included.
HUD/player art stays unscaled at 320x200/240/256. Higher modes retain scaled
artwork, wider gameplay and proportional menus with black borders.

SAVES
Both games share settings/records in this drawer. To retain yours, copy
vk-settings.0, vk-settings.1, vk-records.0 and vk-records.1 from your previous
game drawer if present. Diagnostic .bin files may appear after quitting.
No personal saves or test settings are included.

VALIDATION
Linked 68030 loader checks cover every track/class, resource byte identity,
repeated switching and missing/corrupt/short-read/seek/close failure retries.
All handles close and failed loads cannot enter gameplay.
180 native AROS before/after image pairs, camera records and traces match
exactly: AGA 320x200, direct CGX 320x200/256, both classes, all tracks, 1x1/2x2,
cockpit/overhead and three flyover poses. Both games passed interactive
flyover/filter/drive/sampling/quit tests on 2 MB Chip + 4 MB Fast. A native AGA
missing-data test recovered after restoring the file and retrying.
Native P96 and full RTG requester-to-race coverage remain outstanding.
This is a development build; filtering and direct RTG remain experimental.
'''
reports={}
for root in ['VirtualKarting-TrackLoading','VirtualKarting-Latest']:
 for suffix in ['', '.info', '.zip']:
  old=R/'build'/(root+suffix)
  if old.exists():
   backup=W/('previous-'+root+suffix);assert not backup.exists();shutil.move(old,backup)
 folder=R/'build'/root;folder.mkdir();payload={root+'/'+n:b for n,b in base.items()};payload[root+'.info']=drawer
 archive=R/'build'/(root+'.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,9) as z:
  for name,data in payload.items():
   path=R/'build'/name;path.write_bytes(data);mode=0o644 if name.endswith(('.txt','.info','.dat')) else 0o755;path.chmod(mode)
   info=zipfile.ZipInfo(name,(2026,12,11,0,0,0));info.create_system=3;info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(stat.S_IFREG|mode)<<16;z.writestr(info,data)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and len(z.namelist())==9
  for n,data in payload.items():assert z.read(n)==data==(R/'build'/n).read_bytes()
 report={'archive':str(archive.relative_to(R)),'folder':str(folder.relative_to(R)),'sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size,'runtime_only':True,'required_data':'VK-Tracks.dat','RAM_saved_each_bytes':2442824,'files':{n:sha(d) for n,d in payload.items()}};reports[root]=report
 if root=='VirtualKarting-Latest':(R/'analysis/latest-package.json').write_text(json.dumps(report,indent=2)+'\n')
assert sha(source.read_bytes())=='184736535314c771847b67b976d768730ef6453cc6d176adae26214c3032c0bd'
(R/'analysis/track-stream-package.json').write_text(json.dumps(reports,indent=2)+'\n');print(json.dumps({n:{k:v for k,v in d.items() if k!='files'} for n,d in reports.items()},indent=2))
