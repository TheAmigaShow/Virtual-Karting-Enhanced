"""Package tested controls builds; preserve music milestone and source baseline."""
import hashlib,json,subprocess,tempfile,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]
old=R/'milestones/2026-12-05-music/VK-Music-AGA-RTG-Preview.zip'
old_hash='31e4636fa14f97b0e7619ea16ffd886d4b4ed20f6e5b558368ecbe1802ab31ae'
assert hashlib.sha256(old.read_bytes()).hexdigest()==old_hash
payload={}
with zipfile.ZipFile(old) as z:
 for name in z.namelist():
  if name.startswith(('Source/prototype/','Source/build/','Source/vendor/','Source/tools/')):
   p=R/name.removeprefix('Source/')
   payload[name]=p.read_bytes() if p.is_file() else z.read(name)
for name in ['prototype/joystick_input.s','tools/verify_controls.py','tools/test_native_controls.py',
 'tools/verify_controls_native_trace.py','tools/verify_driven_race.py','tools/package_controls_builds.py']:
 payload['Source/'+name]=(R/name).read_bytes()
for p in (R/'tests/fixtures/driving').iterdir():
 if p.is_file():payload['Source/'+str(p.relative_to(R))]=p.read_bytes()
payload['Session/README.txt']=(R/'analysis/CONTROLS_README.txt').read_bytes()
commands=[]
for mode in ['AGA','RTG']:
 name='VK-Controls-'+mode
 payload['Session/'+name]=(R/'build'/name).read_bytes()
 commands.append(f'vasmm68k_mot -quiet -m68030 -DFRESH_RACE=1 -DSTARTUP_FLYOVER=1 -DNATIVE_SESSION=1 -Fhunkexe -kick1hunks -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o {name} prototype/vk_live_{mode.lower()}.s')
payload['Source/BUILD.txt']=('From Source, with vasm on PATH:\n'+'\n'.join(commands)+
 '\nPrepared assets are included. The Kickstart 1.x large-BSS warning does\n'
 'not apply to the required OS 2+/3. Python CPU checks require unicorn/capstone\n'
 'and binaries under build/. Generic checks accept VK_BUILD_PREFIX=VK-Controls\n'
 'and VK_REPORT_PREFIX=controls (controls-driven for five-lap replay reports).\n'
 'Native checks require the separate FS-UAE/AROS environment/configuration used\n'
 'during development. Original-asset/audio checks require the full project.\n'
 'The packager uses the preserved music milestone as its file manifest;\n'
 'assembling these sources does not require that archive.\n').encode()
for name in ['controls-input-verification.json','controls-aga-native.json','controls-rtg-native.json',
 'controls-qualifying-verification.json','controls-player-verification.json',
 'controls-storage-verification.json','controls-verification.json',
 'controls-driven-aga-verification.json','controls-driven-rtg-verification.json',
 'controls-fidelity-verification.json','CONTROLS_INTEGRATION.md']:
 payload['Verification/'+name]=(R/'analysis'/name).read_bytes()
proof=[]
with tempfile.TemporaryDirectory(prefix='vk-controls-package-',dir='/tmp') as tmp:
 source=Path(tmp)/'Source'
 for name,data in payload.items():
  if name.startswith('Source/'):
   p=Path(tmp)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 for mode in ['AGA','RTG']:
  name='VK-Controls-'+mode
  subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030',
   '-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-Fhunkexe','-kick1hunks',
   '-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,
   'prototype/vk_live_'+mode.lower()+'.s'],cwd=source,check=True)
  expected=payload['Session/'+name];assert (source/name).read_bytes()==expected
  digest=hashlib.sha256(expected).hexdigest()
  assert json.loads(payload[f'Verification/controls-{mode.lower()}-native.json'])['binary_sha256']==digest
  assert json.loads(payload[f'Verification/controls-driven-{mode.lower()}-verification.json'])['binary_sha256']==digest
  for report in ['controls-input-verification.json','controls-player-verification.json']:
   entry=next(x for x in json.loads(payload['Verification/'+report]) if x['backend']==mode)
   assert entry['binary_sha256']==digest
  proof.append(dict(mode=mode,bytes=len(expected),sha256=digest,rebuild='byte-identical',native_check='same binary hash'))
proof_bytes=(json.dumps(proof,indent=2)+'\n').encode()
(R/'analysis/controls-package-verification.json').write_bytes(proof_bytes)
payload['Verification/controls-package-verification.json']=proof_bytes
payload['SHA256SUMS.txt']=''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n'
 for name,data in sorted(payload.items())).encode()
out=R/'build/VK-Controls-AGA-RTG-Preview.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,data in payload.items():z.writestr(name,data)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  digest,name=line.split('  ',1);assert hashlib.sha256(z.read(name)).hexdigest()==digest
assert hashlib.sha256(old.read_bytes()).hexdigest()==old_hash
assert hashlib.sha256((R/'build/VK-Music-AGA-RTG-Preview.zip').read_bytes()).hexdigest()==old_hash
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
