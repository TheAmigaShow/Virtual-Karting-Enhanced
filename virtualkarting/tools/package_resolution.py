"""Package the resolution prototype with a byte-identical source rebuild."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,zipfile
R=Path(__file__).resolve().parents[1]
old=R/'build/VK-Controls-AGA-RTG-Preview.zip'
before=hashlib.sha256(old.read_bytes()).hexdigest()
with zipfile.ZipFile(old) as z:
 payload={name:(R/name[7:]).read_bytes() if (R/name[7:]).is_file() else z.read(name)
          for name in z.namelist() if name.startswith('Source/') and name!='Source/BUILD.txt'}
for name in ['prototype/scene_low.s','prototype/span_low.s','prototype/sky_low.s',
 'vendor/kalms-c2p/normal/c2p2x2_8_c5_gen.s','tools/verify_resolution.py',
 'tools/verify_low_scaler.py','tools/test_native_resolution.py','tools/package_resolution.py']:
 payload['Source/'+name]=(R/name).read_bytes()
for mode in ['AGA','RTG']:payload['Session/VK-Resolution-'+mode]=(R/'build'/('VK-Resolution-'+mode)).read_bytes()
payload['Session/README.txt']=(R/'analysis/RESOLUTION_README.txt').read_bytes()
for name in ['resolution-verification.json','low-scaler-verification.json','resolution-aga-native.json','resolution-rtg-native.json']:
 payload['Verification/'+name]=(R/'analysis'/name).read_bytes()
commands=[]
with tempfile.TemporaryDirectory(dir='/tmp',prefix='vk-resolution-') as tmp:
 root=Path(tmp)
 for name,data in payload.items():
  if name.startswith('Source/'):
   p=root/name[7:];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 for mode in ['AGA','RTG']:
  name='VK-Resolution-'+mode
  args=['-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-Fhunkexe','-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,'prototype/vk_live_'+mode.lower()+'.s']
  subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),*args],cwd=root,check=True)
  assert (root/name).read_bytes()==payload['Session/'+name]
  digest=hashlib.sha256((root/name).read_bytes()).hexdigest()
  assert json.loads(payload['Verification/resolution-'+mode.lower()+'-native.json'])['binary_sha256']==digest
  commands.append('vasmm68k_mot '+' '.join(args))
payload['Source/BUILD.txt']=('Build from this Source directory with vasm on PATH. Prepared assets included.\n'+'\n'.join(commands)+'\n').encode()
payload['SHA256SUMS.txt']=''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n' for name,data in sorted(payload.items())).encode()
out=R/'build/VK-Resolution-AGA-RTG-Prototype.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,data in payload.items():z.writestr(name,data)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
assert hashlib.sha256(old.read_bytes()).hexdigest()==before
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
