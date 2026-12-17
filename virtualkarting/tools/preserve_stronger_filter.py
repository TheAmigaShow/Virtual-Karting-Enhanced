"""Freeze the accepted AGA/RTG delivery and its prepared development inputs."""
from pathlib import Path
import hashlib,json,re,shutil,zipfile
R=Path(__file__).resolve().parents[1];M=R/'milestones/2026-12-11-stronger-filter'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not M.exists(),'Milestones are immutable; do not overwrite.'
receipt=json.loads((R/'analysis/stronger-filter-package.json').read_text())
runtime=R/receipt['archive'];assert sha(runtime)==receipt['sha256']
prior={p.relative_to(R).as_posix():sha(p) for p in (R/'milestones').rglob('*') if p.is_file()}
M.mkdir();S=M/'snapshot';S.mkdir()
shutil.copy2(runtime,M/runtime.name)
for n in ['VK-Mipmap-AGA','VK-Mipmap-RTG']:
 shutil.copy2(R/'build'/n,M/n)
with zipfile.ZipFile(runtime) as z:
 assert z.testzip() is None
 for mode in ['AGA','RTG']:assert z.read('VirtualKarting-StrongerFilter/VK-Intro-'+mode)==(M/('VK-Mipmap-'+mode)).read_bytes()
files=set()
def add_tree(name):
 p=R/name
 if p.is_dir():
  for f in p.rglob('*'):
   if f.is_file() and not any(x in f.parts for x in ['.git','__pycache__']):files.add(f.relative_to(R))
 elif p.is_file():files.add(p.relative_to(R))
for name in ['prototype','tools','vendor','work/mipmap','work/rtg-direct/prototype','work/mipmap-before-strong/prototype','work/rtg-direct-bench/bench.s','analysis/mipmap-strong-bench','analysis/mipmap-bench','analysis/mipmap-native','README.md','ENGINEERING_MANUAL.md','DEVELOPMENT_JOURNAL.md','Makefile','requirements.txt','requirements-mipmap.txt','emulation/aros-direct-full.fs-uae','emulation/README.md']:
 add_tree(name)
# Retain the established prepared-assets manifest, then add current mip evidence.
with zipfile.ZipFile(R/'milestones/2026-12-11-direct-rtg/VK-Direct-RTG-Development-Milestone.zip') as z:
 for n in z.namelist():
  if n.startswith('build/') and (R/n).is_file():files.add(Path(n))
for p in (R/'analysis').iterdir():
 if p.is_file() and (p.suffix in ['.md','.json','.txt'] or 'mipmap' in p.name):files.add(p.relative_to(R))
for n in ['VK-Mipmap-AGA','VK-Mipmap-RTG','VK-Mipmap-RTG-Test-200','VK-Mipmap-RTG-Test-256','VirtualKarting-AGA','VirtualKarting-RTG']:
 files.add(Path('build')/n)
for n in ['original/VirtualKartingAGA.info','original/VirtualKartingAGA/VirtualKartingAGA.info']:add_tree(n)
# Include quoted prepared build dependencies referenced by retained sources.
for f in list(files):
 if f.suffix in ['.s','.i','.c','.h','.py']:
  for name in re.findall(r'''['"](build/[^'"\n]+)['"]''',(R/f).read_text(errors='replace')):
   if (R/name).is_file():files.add(Path(name))
for f in sorted(files):
 dest=S/f;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(R/f,dest)
manifest={f.as_posix():sha(S/f) for f in sorted(files)}
(S/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n')
(M/'prior-milestones-sha256.json').write_text(json.dumps(prior,indent=2)+'\n')
(M/'README.txt').write_text('''Virtual Karting Enhanced — accepted AGA and RTG stronger-filter milestone
11 December 2026

Runtime: VirtualKarting-StrongerFilter.zip, exact user-tested delivery.
F8/G filtering, starts enabled; thresholds1/2 texels per sample, no extra RAM.
Both1x1/2x2 modes and existing display/audio/gameplay paths preserved.

Snapshot contains sources, generated mip integration, prepared assets, tools,
benchmark captures and engineering records. Toolchain/emulator/OS binaries are
not bundled. Existing native P96 and1080p benchmark limitations still apply.
Use snapshot/work/mipmap/prototype and its generated includes for exact builds;
root prototype is the unpatched baseline consumed by tools/build_mipmap.py.
Manifest records byte identity; verification does not replace shipped binaries.
''')
print(json.dumps({'milestone':str(M),'snapshot_files':len(files),'runtime_sha256':sha(M/runtime.name)},indent=2))
