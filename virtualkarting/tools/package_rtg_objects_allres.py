"""Deliver updated RTG alongside the exact accepted AGA in one complete drawer."""
from pathlib import Path
import zipfile,json,hashlib,shutil,stat
R=Path(__file__).resolve().parents[1];M=R/'milestones/2026-12-11-stronger-filter';W=R/'work/rtg-object-allres';sha=lambda b:hashlib.sha256(b).hexdigest()
meta=json.loads((M/'milestone.json').read_text());source=M/'VirtualKarting-StrongerFilter.zip';assert sha(source.read_bytes())==meta['archives'][source.name]['sha256']
bench=json.loads((R/'analysis/rtg-object-allres-benchmark.json').read_text());assert bench['all_images_identical'] and bench['all_traces_identical']
new=(R/'build/VK-Objects-RTG').read_bytes();check=json.loads((R/'analysis/rtg-object-allres-mipmap-verification.json').read_text())[0];assert check['sha256']==sha(new)
assert b'DH0:DirectLibs/' not in new
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None
 base={n.split('/',1)[1]:z.read(n) for n in z.namelist() if '/' in n}
 drawer=z.read('VirtualKarting-StrongerFilter.info')
base['VK-Intro-RTG']=new
assert sha(base['VK-Intro-AGA'])==meta['binaries']['VK-Mipmap-AGA']
readme=base['ReadMe.txt'].decode('ascii')
readme=readme.replace('latest development build, STRONGER ground filter','latest development build, RTG OBJECT UPDATE')
readme=readme.replace('VALIDATION STATUS\n','''RTG OBJECT UPDATE
The faster object-drawing path now covers every supported RTG resolution,
including1920x1080. It reuses7.5KiB of scratch storage and performs no per-frame
allocation. AGA is exactly the accepted stronger-filter milestone executable.
Controls, filtering, menus, HUD/player art and display selection are unchanged.

VALIDATION STATUS
Paired native CGX/AROS benchmarks at320x256,1280x720 and1920x1080 matched all
captured images exactly before/after. Object drawing is faster in higher modes;
overall frame gains depend on ground,sky,HUD and display costs.
''')
readme=readme.replace('The unchanged driving, toggle and Esc paths were verified in the previous\nfeedback revision. Native P96 and full requester-to-race validation remain\noutstanding.','The updated linked game passes toggle/notice checks. Native benchmark runs\nreturned to the shell after direct display cleanup. Driving input is unchanged.\nNative P96 and full requester-to-race validation remain outstanding.')
base['ReadMe.txt']=readme.encode('ascii')
reports={}
for root in ['VirtualKarting-ObjectUpdate','VirtualKarting-Latest']:
 folder=R/'build'/root;icon=R/'build'/(root+'.info')
 if folder.exists():
  backup=W/('previous-'+root);assert not backup.exists();shutil.move(folder,backup)
 if icon.exists():shutil.move(icon,W/('previous-'+root+'.info'))
 folder.mkdir();payload={root+'/'+n:b for n,b in base.items()};payload[root+'.info']=drawer
 archive=R/'build'/(root+'.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,9) as z:
  for name,data in payload.items():
   path=R/'build'/name;path.write_bytes(data);mode=0o644 if name.endswith(('.txt','.info')) else 0o755;path.chmod(mode)
   info=zipfile.ZipInfo(name,(2026,12,11,0,0,0));info.create_system=3;info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(stat.S_IFREG|mode)<<16;z.writestr(info,data)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and len(z.namelist())==8
  for n,data in payload.items():assert z.read(n)==data==(R/'build'/n).read_bytes()
 report={'archive':str(archive.relative_to(R)),'folder':str(folder.relative_to(R)),'sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size,'runtime_only':True,'AGA_unchanged_from_milestone':True,'RTG_object_path_updated':True,'files':{n:sha(d) for n,d in payload.items()}}
 reports[root]=report
 if root=='VirtualKarting-Latest':(R/'analysis/latest-package.json').write_text(json.dumps(report,indent=2)+'\n')
for n,h in meta['binaries'].items():assert sha((M/n).read_bytes())==h
for n,e in meta['archives'].items():assert sha((M/n).read_bytes())==e['sha256']
(R/'analysis/rtg-object-allres-package.json').write_text(json.dumps(reports,indent=2)+'\n');print(json.dumps({n:{k:v for k,v in d.items() if k!='files'} for n,d in reports.items()},indent=2))
