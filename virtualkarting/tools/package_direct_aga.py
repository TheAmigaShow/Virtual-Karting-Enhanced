from pathlib import Path
import zipfile,hashlib,tempfile,subprocess,json
R=Path(__file__).resolve().parents[1]
old=R/'build/VK-Performance-Diagnostics.zip';saved=hashlib.sha256(old.read_bytes()).hexdigest()
with zipfile.ZipFile(old) as z:
 payload={n:(R/n[7:]).read_bytes() if (R/n[7:]).is_file() else z.read(n) for n in z.namelist() if n.startswith('Source/') and n!='Source/BUILD.txt'}
for n in ['prototype/planar_overlay.s','prototype/planar_hud.s','prototype/planar_palette.s',
 'tools/build_planar_overlay.py','tools/verify_planar_overlay.py','tools/verify_direct_aga.py','tools/test_native_direct.py','tools/package_direct_aga.py']:
 payload['Source/'+n]=(R/n).read_bytes()
name='VK-Direct-AGA';payload['Session/'+name]=(R/'build'/name).read_bytes()
payload['Session/README.txt']=(R/'analysis/DIRECT_AGA_README.txt').read_bytes()
payload['read_performance.py']=(R/'tools/read_performance.py').read_bytes()
for n in ['direct-aga-verification.json','planar-overlay-verification.json','profile-VK-Direct-AGA.json']:
 payload['Verification/'+n]=(R/'analysis'/n).read_bytes()
digest=hashlib.sha256(payload['Session/'+name]).hexdigest()
assert json.loads(payload['Verification/direct-aga-verification.json'])['binary_sha256']==digest
assert json.loads(payload['Verification/profile-VK-Direct-AGA.json'])['sha256']==digest
args=['-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-DPERF_PROFILE=1','-DAGA_DIRECT_LOW=1','-Fhunkexe','-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,'prototype/vk_live_aga.s']
with tempfile.TemporaryDirectory(dir='/tmp',prefix='vk-direct-') as tmp:
 root=Path(tmp)
 for n,d in payload.items():
  if n.startswith('Source/'):
   p=root/n[7:];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(d)
 subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),*args],cwd=root,check=True)
 assert (root/name).read_bytes()==payload['Session/'+name]
payload['Source/BUILD.txt']=('From Source with vasm on PATH (prepared assets/generated overlays included):\nvasmm68k_mot '+' '.join(args)+'\nRegenerating planar_palette.s uses system Python with sympy; assembly does not.\n').encode()
payload['SHA256SUMS.txt']=''.join(hashlib.sha256(d).hexdigest()+'  '+n+'\n' for n,d in sorted(payload.items())).encode()
out=R/'build/VK-Direct-AGA-Prototype.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for n,d in payload.items():z.writestr(n,d)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  sha,n=line.split('  ',1);assert hashlib.sha256(z.read(n)).hexdigest()==sha
assert hashlib.sha256(old.read_bytes()).hexdigest()==saved
print(out,out.stat().st_size,digest)
