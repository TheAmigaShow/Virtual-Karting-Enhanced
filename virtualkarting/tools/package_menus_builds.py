"""Package tested main/options/qualifying builds; preserve previous releases."""
import hashlib,json,subprocess,tempfile,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]
old=R/'build/VK-Records-AGA-RTG-Preview.zip'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='ad133665d4da167e8cb10a4480af01bedd1310c25e95a14bb0730f86fa29bfba'
payload={}
with zipfile.ZipFile(old) as z:
 for name in z.namelist():
  if name.startswith(('Source/prototype/','Source/build/','Source/vendor/')):
   p=R/name.removeprefix('Source/')
   payload[name]=p.read_bytes() if p.is_file() else z.read(name)
for name in ['prototype/session_menus.s','tools/cpu_hunks.py','tools/prepare_session_assets.py',
 'tools/verify_native_session.py','tools/verify_session_edges.py','tools/verify_session_records.py',
 'tools/verify_native_menus.py','tools/verify_qualifying_laps.py','tools/test_native_menus.py','tools/test_native_records_io.py',
 'tools/run_aros_display.py','tools/emulator_input.py','tools/sdl_video_init_workaround.c',
 'tools/package_menus_builds.py']:
 payload['Source/'+name]=(R/name).read_bytes()
payload['Session/README.txt']=(R/'analysis/MENUS_README.txt').read_bytes()
commands=[]
for mode in ['AGA','RTG']:
 name='VK-Menus-'+mode
 payload['Session/'+name]=(R/'build'/name).read_bytes()
 commands.append(f'vasmm68k_mot -quiet -m68030 -DFRESH_RACE=1 -DSTARTUP_FLYOVER=1 -DNATIVE_SESSION=1 -Fhunkexe -kick1hunks -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o {name} prototype/vk_live_{mode.lower()}.s')
payload['Source/BUILD.txt']=('From Source, with vasm on PATH:\n'+'\n'.join(commands)+
 '\n\nPrepared assets are included. The large-BSS Kickstart 1.x warning does\n'
 'not apply to the required OS 2+/3. Python CPU checks require unicorn/capstone\n'
 'and binaries under build/. For generic checks set VK_BUILD_PREFIX=VK-Menus\n'
 'and VK_REPORT_PREFIX=menus. Native checks require the separate FS-UAE/AROS\n'
 'environment/configuration used during development. Packaging uses the prior\n'
 'release as its manifest; assembling this package does not require it.\n').encode()
for name in ['menus-storage-verification.json','menus-verification.json','menus-edge-verification.json',
 'menus-qualifying-verification.json','menus-lap-verification.json','menus-aga-smoke.json','menus-rtg-smoke.json','menus-native-io.json',
 'MENUS_INTEGRATION.md']:
 payload['Verification/'+name]=(R/'analysis'/name).read_bytes()
proof=[]
with tempfile.TemporaryDirectory(prefix='vk-menus-package-',dir='/tmp') as tmp:
 source=Path(tmp)/'Source'
 for name,data in payload.items():
  if name.startswith('Source/'):
   p=Path(tmp)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 for mode in ['AGA','RTG']:
  name='VK-Menus-'+mode
  subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030',
   '-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-Fhunkexe','-kick1hunks',
   '-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,
   'prototype/vk_live_'+mode.lower()+'.s'],cwd=source,check=True)
  expected=payload['Session/'+name];assert (source/name).read_bytes()==expected
  digest=hashlib.sha256(expected).hexdigest()
  assert json.loads(payload[f'Verification/menus-{mode.lower()}-smoke.json'])['binary_sha256']==digest
  proof.append(dict(mode=mode,bytes=len(expected),sha256=digest,rebuild='byte-identical',native_check='same binary hash'))
proof_bytes=(json.dumps(proof,indent=2)+'\n').encode()
(R/'analysis/menus-package-verification.json').write_bytes(proof_bytes)
payload['Verification/menus-package-verification.json']=proof_bytes
payload['SHA256SUMS.txt']=''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n'
 for name,data in sorted(payload.items())).encode()
out=R/'build/VK-Menus-AGA-RTG-Preview.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,data in payload.items():z.writestr(name,data)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  digest,name=line.split('  ',1);assert hashlib.sha256(z.read(name)).hexdigest()==digest
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
