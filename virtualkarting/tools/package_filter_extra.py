"""Complete runtime-only AGA/RTG drawer; retain accepted archives and prior Latest."""
from pathlib import Path
import zipfile,json,hashlib,shutil,stat
R=Path(__file__).resolve().parents[1];W=R/'work/filter-extra';M=R/'milestones/2026-12-11-stronger-filter'
sha=lambda b:hashlib.sha256(b).hexdigest()
source=R/'build/VirtualKarting-ObjectUpdate.zip'
assert sha(source.read_bytes())=='11a4325cf05b6a0127eec7760e9556dc76089e263150d44f08fdeb77532b78b2'
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None
 base={n.split('/',1)[1]:z.read(n) for n in z.namelist() if '/' in n}
 drawer=z.read('VirtualKarting-ObjectUpdate.info')
checks=json.loads((R/'analysis/filter-extra-linked-verification.json').read_text())
bench=json.loads((R/'analysis/filter-extra-benchmark.json').read_text());assert len(bench['checks'])==6
native=json.loads((R/'analysis/filter-extra-native-verification.json').read_text())
assert len(native)==2 and all(x['Esc_returned_to_shell'] and not x['visual_review_pending'] for x in native)
for backend in ['AGA','RTG']:
 name='VK-Filter-'+backend;b=(R/'build'/name).read_bytes()
 check=next(x for x in checks if x['build']==name);assert check['sha256']==sha(b)
 assert b'DH0:DirectLibs/' not in b
 base['VK-Intro-'+backend]=b
base['ReadMe.txt']=b'''Virtual Karting Enhanced - Latest
11 December 2026 - EXTRA FILTER AND FLYOVER

START HERE
Extract this complete drawer anywhere on your Amiga drive. Double-click:
  VirtualKarting-AGA  - AGA display, 68030 or later.
  VirtualKarting-RTG  - RTG display, with a screen-mode requester.

Keep every supplied file together. The VK-Intro files are the game payloads;
their names do not mean they are old versions. Artwork, tracks and music are
embedded. No source, older download, WHDLoad install or DH0: root files needed.
Includes title/credits/OTM, menus, music, driving, records, 1x1/2x2, ground
filtering, and RTG variable-resolution/direct-buffer rendering. Previous
accepted milestones are preserved separately.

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

FILTER SETTINGS
Extra is the new default in both games. It adds 8x8 and 16x16 prefiltered
texture levels and extends the filtered band roughly 50% farther down the
track. Coverage follows the camera and resolution, not hard-coded rows.
Strong preserves the previous accepted cockpit filter. Off is unfiltered.
Both filtering strengths now also apply to the opening track flyover.
Menus, HUD/player artwork, objects and overhead-view rendering are unchanged.
The setting is an A/B quality comparison and is not saved between launches.

The new levels add 30 KiB across all three tracks, bringing total mip texture
storage to 510 KiB. Sampling still uses one texture lookup per pixel/sample.
RTG retains the faster object path at every supported resolution.

DISPLAY AND REQUIREMENTS
68030 or later; Amiga custom chips for audio. AGA needs AGA hardware/emulation.
RTG needs graphics.library v40, asl.library v38+, an RTG driver and indexed
8-bit modes. P96 and CyberGraphX paths are included; unsupported direct
mappings use the buffered fallback. No 16/24/32-bit modes in this build.
Lowest tested system RAM: 2 MB Chip + 8 MB Fast, on clean AROS startup, with
AGA 320x200 and direct CGX 320x256 (flyover, driving and quit). Allow 16 MB
Fast for Workbench/driver headroom; 32 MB is recommended for higher RTG modes.
This is the lowest tested configuration, not an exhaustive minimum. The RTG
test used 16 MB separate graphics RAM; its minimum has not been established.
Your emulator, ROM, OS and RTG driver are not included.
HUD/player art stays unscaled at 320x200/240/256. Higher modes retain scaled
artwork, wider gameplay and proportional menus with black borders.

SAVES
Both games share settings/records in this drawer. To retain yours, copy
vk-settings.0, vk-settings.1, vk-records.0 and vk-records.1 from your previous
game drawer if present. Diagnostic .bin files may appear after quitting.
No personal saves or test settings are included.

VALIDATION
Linked 68030 checks cover filter levels, three-state input, flyover notices
and write guards. Independent resolution checks include odd edges and 1080p.
Paired AROS benchmarks cover AGA 320x200 and direct CGX 320x200/256, three
tracks and both sampling modes. Strong cockpit and Off flyover match the
previous build; all overhead captures match. Native flyover/input/quit smoke
tests cover AGA and CGX. Results are emulator-relative, not WinUAE FPS claims.
Native P96 and full requester-to-race coverage remain outstanding.
This is a development build; filtering and direct RTG remain experimental.
'''
reports={}
for root in ['VirtualKarting-ExtraFilter','VirtualKarting-Latest']:
 for suffix in ['', '.info', '.zip']:
  old=R/'build'/(root+suffix)
  if old.exists():
   backup=W/('previous-'+root+suffix);assert not backup.exists();shutil.move(old,backup)
 folder=R/'build'/root;folder.mkdir();payload={root+'/'+n:b for n,b in base.items()};payload[root+'.info']=drawer
 archive=R/'build'/(root+'.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,9) as z:
  for name,data in payload.items():
   path=R/'build'/name;path.write_bytes(data);mode=0o644 if name.endswith(('.txt','.info')) else 0o755;path.chmod(mode)
   info=zipfile.ZipInfo(name,(2026,12,11,0,0,0));info.create_system=3;info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(stat.S_IFREG|mode)<<16;z.writestr(info,data)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and len(z.namelist())==8
  for n,data in payload.items():assert z.read(n)==data==(R/'build'/n).read_bytes()
 report={'archive':str(archive.relative_to(R)),'folder':str(folder.relative_to(R)),'sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size,'runtime_only':True,'default_filter':'Extra','flyover_filtering':True,'RTG_object_update_retained':True,'files':{n:sha(d) for n,d in payload.items()}}
 reports[root]=report
 if root=='VirtualKarting-Latest':(R/'analysis/latest-package.json').write_text(json.dumps(report,indent=2)+'\n')
meta=json.loads((M/'milestone.json').read_text())
for n,h in meta['binaries'].items():assert sha((M/n).read_bytes())==h
for n,e in meta['archives'].items():assert sha((M/n).read_bytes())==e['sha256']
assert sha(source.read_bytes())=='11a4325cf05b6a0127eec7760e9556dc76089e263150d44f08fdeb77532b78b2'
(R/'analysis/filter-extra-package.json').write_text(json.dumps(reports,indent=2)+'\n')
print(json.dumps({n:{k:v for k,v in d.items() if k!='files'} for n,d in reports.items()},indent=2))
