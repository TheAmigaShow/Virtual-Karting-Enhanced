"""Freeze user-designated final release; verify exact prepared-source rebuilds."""
from pathlib import Path
import json,hashlib,shutil,zipfile,subprocess
R=Path(__file__).resolve().parents[1];M=R/'milestones/2026-12-11-final';S=M/'snapshot';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not M.exists(),'Final release is immutable'
receipt=json.loads((R/'analysis/latest-package.json').read_text());runtime=R/receipt['archive'];assert sha(runtime)==receipt['sha256']=='1a1c665eea0caa53d59070aec8431a45e184892917d30bbb0c9e29f0c1bc6151'
M.mkdir();S.mkdir()
with (R/'DEVELOPMENT_JOURNAL.md').open('a') as f:f.write('\n## Final release designated — 11 December 2026\n\nUser: "Lets call that a final". Freeze the current AGA/RTG current-track-loading\nrelease without gameplay changes. Required shared VK-Tracks.dat remains bundled.\nExact delivered ZIP, prepared source/assets, engineering records and checksums\nare preserved in milestones/2026-12-11-final. Final is user acceptance, not a\nclaim of additional native P96 or full requester/high-resolution RAM validation.\n')
with (R/'ENGINEERING_MANUAL.md').open('a') as f:f.write('\n### Final release — 11 December 2026\n\nUser designated the current-track-loading AGA/RTG package final. Exact runtime\nand prepared development snapshot: milestones/2026-12-11-final. Preserve it\nunchanged; any future work is a successor. No further optimisation is queued.\n')
shutil.copy2(runtime,M/'VirtualKarting-Enhanced-Final.zip');shutil.copy2(runtime,R/'build/VirtualKarting-Enhanced-Final.zip')
# Established prepared inputs plus current source, generated renderer and loader.
old=R/'milestones/2026-12-11-stronger-filter/snapshot/build'
shutil.copytree(old,S/'build')
for name in ['prototype','tools','vendor']:
 shutil.copytree(R/name,S/name,ignore=shutil.ignore_patterns('__pycache__','.git'))
for name in ['work/rtg-object-allres','work/filter-extra','work/flyover-small','work/track-stream']:
 src=R/name;dest=S/name;dest.mkdir(parents=True,exist_ok=True)
 for p in src.iterdir():
  if p.is_file():shutil.copy2(p,dest/p.name)
 shutil.copytree(src/'prototype',dest/'prototype',ignore=shutil.ignore_patterns('__pycache__'))
for name in ['README.md','ENGINEERING_MANUAL.md','DEVELOPMENT_JOURNAL.md','Makefile','requirements.txt']:
 if (R/name).is_file():shutil.copy2(R/name,S/name)
for p in (R/'analysis').iterdir():
 if p.is_file() and p.suffix in ['.json','.md','.txt']:
  q=S/'analysis'/p.name;q.parent.mkdir(exist_ok=True);shutil.copy2(p,q)
for name in ['VK-TrackStream-AGA','VK-TrackStream-RTG','VK-Tracks.dat']:
 shutil.copy2(R/'build'/name,S/'build'/name)
# Overlay current build inputs (not historical executables/archives) referenced by source.
import re
for p in list(S.rglob('*')):
 if p.is_file() and p.suffix in ['.s','.i','.c','.h']:
  for n in re.findall(r'''['"](build/[^'"\n]+)['"]''',p.read_text(errors='replace')):
   if (R/n).is_file():shutil.copy2(R/n,S/n)
flags=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION'];check=M/'rebuild-check';check.mkdir()
rebuild={}
for b,src,ex in [('AGA','vk_live_aga.s',['AGA_DIRECT_LOW','AGA_FIXED_C2P']),('RTG','vk_live_rtg.s',['RTG_VARIABLE'])]:
 out=check/('VK-TrackStream-'+b)
 cmd=[str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030']+['-D'+x+'=1' for x in flags+ex]+['-Fhunkexe','-kick1hunks','-Iwork/track-stream/prototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',str(out),'work/track-stream/prototype/'+src]
 subprocess.run(cmd,cwd=S,check=True,capture_output=True);assert out.read_bytes()==(R/'build'/out.name).read_bytes();rebuild[b]={'byte_identical':True,'sha256':sha(out)}
manifest={p.relative_to(S).as_posix():sha(p) for p in sorted(S.rglob('*')) if p.is_file()};(S/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n')
archive=M/'VirtualKarting-Enhanced-Final-Development.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,6) as z:
 for p in sorted(S.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(S))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h
report={'designation':'Final, user accepted 11 December 2026','runtime_sha256':sha(M/'VirtualKarting-Enhanced-Final.zip'),'development_sha256':sha(archive),'snapshot_files':len(manifest),'rebuilds':rebuild,'required_companion':'VK-Tracks.dat','validation_scope':'Preserves existing validation; no new native driver coverage.'}
(M/'final-release.json').write_text(json.dumps(report,indent=2)+'\n')
(M/'README.txt').write_text('''Virtual Karting Enhanced — Final AGA + RTG, 11 December 2026

Runtime ZIP is the exact accepted Latest delivery, unchanged. Its internal
drawer remains VirtualKarting-Latest. Keep VK-Tracks.dat beside both games.
The development snapshot includes source/prepared assets, tools and engineering
records. Both final binaries were rebuilt from this isolated snapshot and
matched exactly. Toolchain, ROM, emulator and OS binaries are not included.
Current builder: tools/build_track_stream.py. Compiler/assembler setup is
recorded in the engineering manual. Earlier milestones remain unchanged.
''')
assert sha(runtime)==receipt['sha256'];print(json.dumps(report,indent=2))
