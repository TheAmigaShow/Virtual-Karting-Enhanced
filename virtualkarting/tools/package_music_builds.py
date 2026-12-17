"""Package the tested music builds without replacing earlier releases."""
import hashlib,json,subprocess,tempfile,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]
old=R/'build/VK-Menus-AGA-RTG-Preview.zip'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='3cada76effaaf7c42bda4f496661cfa123c4ff48322f4632e8a38a682b4d4270'
payload={}
with zipfile.ZipFile(old) as z:
 for name in z.namelist():
  if name.startswith(('Source/prototype/','Source/build/','Source/vendor/','Source/tools/')):
   p=R/name.removeprefix('Source/')
   payload[name]=p.read_bytes() if p.is_file() else z.read(name)
for name in ['prototype/native_music.s','tools/verify_music_assets.py',
 'tools/verify_music_player.py','tools/verify_music_capture.py','tools/test_native_music.py',
 'tools/verify_audio_requests.py','tools/package_music_builds.py',
 'vendor/ptplayer-aminet/ptplayer.asm','vendor/ptplayer-aminet/ptplayer.h',
 'vendor/ptplayer-aminet/ptplayer.readme','vendor/ptplayer-aminet/LICENSE',
 'vendor/ptplayer-aminet/INTEGRATION.md']:
 payload['Source/'+name]=(R/name).read_bytes()
payload['Session/README.txt']=(R/'analysis/MUSIC_README.txt').read_bytes()
commands=[]
for mode in ['AGA','RTG']:
 name='VK-Music-'+mode
 payload['Session/'+name]=(R/'build'/name).read_bytes()
 commands.append(f'vasmm68k_mot -quiet -m68030 -DFRESH_RACE=1 -DSTARTUP_FLYOVER=1 -DNATIVE_SESSION=1 -Fhunkexe -kick1hunks -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o {name} prototype/vk_live_{mode.lower()}.s')
payload['Source/BUILD.txt']=('From Source, with vasm on PATH:\n'+'\n'.join(commands)+
 '\n\nPrepared assets are included. The large-BSS Kickstart 1.x warning does\n'
 'not apply to the required OS 2+/3. Python CPU checks require unicorn/capstone\n'
 'and binaries under build/. For generic checks set VK_BUILD_PREFIX=VK-Music\n'
 'and VK_REPORT_PREFIX=music. Native checks require the separate FS-UAE/AROS\n'
 'environment/configuration used during development. Original-asset checks\n'
 'require the original extracted hunks; capture checks require the native WAVs.\n'
 'Packaging uses the prior release as its manifest; assembling this package\n'
 'does not require it. ptplayer is configured and included by native_music.s.\n').encode()
for name in ['music-assets-verification.json','music-player-verification.json',
 'music-capture-verification.json','music-aga-smoke.json','music-rtg-smoke.json',
 'music-request-verification.json','music-verification.json','music-edge-verification.json',
 'music-storage-verification.json','MUSIC_INTEGRATION.md']:
 payload['Verification/'+name]=(R/'analysis'/name).read_bytes()
proof=[]
with tempfile.TemporaryDirectory(prefix='vk-music-package-',dir='/tmp') as tmp:
 source=Path(tmp)/'Source'
 for name,data in payload.items():
  if name.startswith('Source/'):
   p=Path(tmp)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 for mode in ['AGA','RTG']:
  name='VK-Music-'+mode
  subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030',
   '-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-Fhunkexe','-kick1hunks',
   '-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,
   'prototype/vk_live_'+mode.lower()+'.s'],cwd=source,check=True)
  expected=payload['Session/'+name];assert (source/name).read_bytes()==expected
  digest=hashlib.sha256(expected).hexdigest()
  assert json.loads(payload[f'Verification/music-{mode.lower()}-smoke.json'])['binary_sha256']==digest
  proof.append(dict(mode=mode,bytes=len(expected),sha256=digest,rebuild='byte-identical',native_check='same binary hash'))
proof_bytes=(json.dumps(proof,indent=2)+'\n').encode()
(R/'analysis/music-package-verification.json').write_bytes(proof_bytes)
payload['Verification/music-package-verification.json']=proof_bytes
payload['SHA256SUMS.txt']=''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n'
 for name,data in sorted(payload.items())).encode()
out=R/'build/VK-Music-AGA-RTG-Preview.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,data in payload.items():z.writestr(name,data)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  digest,name=line.split('  ',1);assert hashlib.sha256(z.read(name)).hexdigest()==digest
assert hashlib.sha256(old.read_bytes()).hexdigest()=='3cada76effaaf7c42bda4f496661cfa123c4ff48322f4632e8a38a682b4d4270'
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
