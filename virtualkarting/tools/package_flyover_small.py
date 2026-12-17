"""Deliver reduced-backup successors together, preserving accepted ExtraFilter."""
from pathlib import Path
import zipfile,json,hashlib,shutil,stat
R=Path(__file__).resolve().parents[1];W=R/'work/flyover-small';sha=lambda b:hashlib.sha256(b).hexdigest()
source=R/'build/VirtualKarting-ExtraFilter.zip';assert sha(source.read_bytes())=='79591da035f1fb504c44e366152663e6eb7527553ae1e1ebc39efcb8c18b0fa9'
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None
 base={n.split('/',1)[1]:z.read(n) for n in z.namelist() if '/' in n};drawer=z.read('VirtualKarting-ExtraFilter.info')
checks=json.loads((R/'analysis/flyover-small-verification.json').read_text());assert len(checks)==24 and all(x['excluded_ranges_unwritten'] and x['restored_state_identical'] for x in checks)
native=json.loads((R/'analysis/flyover-small-native-verification.json').read_text());assert len(native)==2 and all(x['Esc_returned_to_shell'] and not x['visual_review_pending'] for x in native)
comparisons=json.loads((R/'analysis/flyover-small-native-comparison.json').read_text());assert len(comparisons)==3 and all(x['mipmap-frames.bin']['identical'] for x in comparisons)
build=json.loads((R/'analysis/flyover-small-build.json').read_text())
for backend in ['AGA','RTG']:
 b=(R/'build'/build[backend]['name']).read_bytes();assert sha(b)==build[backend]['sha256'];assert b'DH0:DirectLibs/' not in b;base['VK-Intro-'+backend]=b
readme=base['ReadMe.txt'].decode('ascii').replace('EXTRA FILTER AND FLYOVER','REDUCED FLYOVER RAM')
readme=readme.replace('FILTER SETTINGS\n','''FLYOVER MEMORY UPDATE
The flyover backup now uses about 431 KiB instead of 1.93 MiB, preserving
mutable state while leaving unchanged source artwork/textures in place.
Net saving: 1,578,648 bytes (1.51 MiB) per game, including the copy-code change.
Loaded executable allocations: AGA 6.15 MiB, RTG 6.11 MiB, before OS, audio
and dynamic display/artwork allocations. The save applies at startup and
throughout gameplay; the download stays similar because this was zero-filled
workspace. No new lower minimum machine specification is claimed.
Images, filter settings, controls, music and race behaviour are unchanged.

FILTER SETTINGS
''')
readme=readme.replace('VALIDATION\n','''VALIDATION
Reduced-backup checks compare complete original flyover scripts and repeated
skips on all tracks, both engine classes and race/qualifying modes. Excluded
asset ranges are guarded against writes; restored state matches the old build.
Ninety native AGA/CGX image pairs, camera records and traces match exactly.
Live flyover/drive/sampling/quit smoke tests passed on 2 MB Chip + 8 MB Fast.
The checks below also describe the retained prior filtering work.
''')
base['ReadMe.txt']=readme.encode('ascii');reports={}
for root in ['VirtualKarting-RAMUpdate','VirtualKarting-Latest']:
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
 report={'archive':str(archive.relative_to(R)),'folder':str(folder.relative_to(R)),'sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size,'runtime_only':True,'default_filter':'Extra','RAM_saved_each_bytes':1578648,'files':{n:sha(d) for n,d in payload.items()}};reports[root]=report
 if root=='VirtualKarting-Latest':(R/'analysis/latest-package.json').write_text(json.dumps(report,indent=2)+'\n')
assert sha(source.read_bytes())=='79591da035f1fb504c44e366152663e6eb7527553ae1e1ebc39efcb8c18b0fa9'
(R/'analysis/flyover-small-package.json').write_text(json.dumps(reports,indent=2)+'\n');print(json.dumps({n:{k:v for k,v in d.items() if k!='files'} for n,d in reports.items()},indent=2))
