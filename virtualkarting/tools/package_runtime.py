"""Runtime-only friend package: exact verified games, launchers and icons."""
from pathlib import Path
import hashlib,json,stat,subprocess,tempfile,zipfile
R=Path(__file__).resolve().parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
root='VirtualKarting-Enhanced/'
payload={root+'ReadMe.txt':(R/'analysis/RUNTIME_README.txt').read_bytes(),root[:-1]+'.info':(R/'original/VirtualKartingAGA.info').read_bytes()}
native=json.loads((R/'analysis/runtime-native-verification.json').read_text())
icons=json.loads((R/'analysis/runtime-icons/verification.json').read_text())
launcher=json.loads((R/'analysis/runtime-launcher-verification.json').read_text())
for mode in ['AGA','RTG']:
 game='VK-Intro-'+mode;launch='VirtualKarting-'+mode;icon=launch+'.info'
 for name in [game,launch,icon]:payload[root+name]=(R/'build'/name).read_bytes()
 evidence=next(x for x in native if x['backend']==mode)
 for key,name in [('game_sha256',game),('launcher_sha256',launch),('icon_sha256',icon)]:assert evidence[key]==sha(payload[root+name])
 assert icons[mode]['sha256']==sha(payload[root+icon])
 assert next(x for x in launcher if x['backend']==mode)['sha256']==sha(payload[root+launch])
 with tempfile.TemporaryDirectory(prefix='vk-runtime-') as temp:
  dest=Path(temp)/launch
  flags=['-DLAUNCH_RTG=1'] if mode=='RTG' else []
  subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030',*flags,'-Fhunkexe','-o',str(dest),'prototype/workbench_launcher.s'],cwd=R,check=True)
  assert dest.read_bytes()==payload[root+launch]
# Exactly two games, two launchers, their icons, the original drawer icon, readme.
assert len(payload)==8
out=R/'build/VirtualKarting-Enhanced-Friend-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,data in sorted(payload.items()):
  info=zipfile.ZipInfo(name,(2026,12,7,0,0,0));info.create_system=3;info.compress_type=zipfile.ZIP_DEFLATED
  executable=not name.endswith(('.info','.txt'))
  info.external_attr=(stat.S_IFREG|(0o755 if executable else 0o644))<<16
  z.writestr(info,data)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 assert set(z.namelist())==set(payload)
 for name,data in payload.items():assert z.read(name)==data
report=dict(archive=out.name,sha256=sha(out.read_bytes()),bytes=out.stat().st_size,runtime_only=True,source_included=False,personal_saves_included=False,files={n:dict(bytes=len(b),sha256=sha(b)) for n,b in sorted(payload.items())},launcher_exact_source_rebuilds=['AGA','RTG'],zip_crc=True)
(R/'analysis/runtime-package-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='files'},indent=2))
