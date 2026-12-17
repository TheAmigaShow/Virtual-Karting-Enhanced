"""Runtime-only mipmap A/B package, separate from all preserved milestones."""
from pathlib import Path
import json,hashlib,zipfile,stat
R=Path(__file__).resolve().parents[1];root='VirtualKarting-Mipmap-Prototype/';sha=lambda b:hashlib.sha256(b).hexdigest()
payload={root+'README.txt':(R/'analysis/MIPMAP_README.txt').read_bytes(),root[:-1]+'.info':(R/'original/VirtualKartingAGA.info').read_bytes()}
for backend in ['AGA','RTG']:
 payload[root+backend+'.info']=(R/'original/VirtualKartingAGA.info').read_bytes()
 for src,dst in [(f'VK-Mipmap-{backend}',f'VK-Intro-{backend}'),(f'VirtualKarting-{backend}',f'VirtualKarting-{backend}'),(f'VirtualKarting-{backend}.info',f'VirtualKarting-{backend}.info')]:payload[root+backend+'/'+dst]=(R/'build'/src).read_bytes()
linked=json.loads((R/'analysis/mipmap-linked-verification.json').read_text())
for backend in ['AGA','RTG']:
 evidence=next(e for e in linked if e['build']=='VK-Mipmap-'+backend)
 assert evidence['sha256']==sha(payload[root+backend+'/VK-Intro-'+backend])
 assert evidence['linked_F8_handler_verified'] and evidence['linked_ground_dispatch_verified']
assert b'DH0:DirectLibs/' not in payload[root+'RTG/VK-Intro-RTG']
m=R/'milestones/2026-12-11-direct-rtg';meta=json.loads((m/'milestone.json').read_text())
for n,h in meta['binaries'].items():assert sha((R/'build'/n).read_bytes())==h
for n,e in meta['archives'].items():assert sha((m/n).read_bytes())==e['sha256']
archive=R/'build/VirtualKarting-Mipmap-AGA-RTG-Prototype.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,9) as z:
 for n,data in payload.items():
  info=zipfile.ZipInfo(n,(2026,12,11,0,0,0));info.create_system=3;info.compress_type=zipfile.ZIP_DEFLATED
  info.external_attr=(stat.S_IFREG|(0o644 if n.endswith(('.txt','.info')) else 0o755))<<16;z.writestr(info,data)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.namelist())==len(payload)
 for n,data in payload.items():assert z.read(n)==data
report={'archive':str(archive.relative_to(R)),'bytes':archive.stat().st_size,'sha256':sha(archive.read_bytes()),'runtime_only':True,'earlier_milestones_unchanged':True,'files':{n:sha(b) for n,b in payload.items()}}
(R/'analysis/mipmap-package.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
