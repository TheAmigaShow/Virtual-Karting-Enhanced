"""Ship the AGA-only candidate with reproducible source, evidence and journal."""
from pathlib import Path
import zipfile,hashlib,tempfile,subprocess,json
R=Path(__file__).resolve().parents[1];sha=lambda d:hashlib.sha256(d).hexdigest()
old=R/'build/VK-Compose-AGA-RTG.zip';oldsha=sha(old.read_bytes())
with zipfile.ZipFile(old) as z:
 payload={n:(R/n[7:]).read_bytes() if (R/n[7:]).is_file() else z.read(n) for n in z.namelist() if n.startswith('Source/') and n!='Source/BUILD.txt'}
for n in ['prototype/c2p2x2_fixed.s','prototype/planar_stores.s','tools/build_fixed_c2p.py','tools/build_planar_stores.py','tools/verify_fixed_c2p.py','tools/verify_planar_fast_overlay.py','tools/verify_planar_aga.py','tools/profile_planar.py','tools/package_planar.py','DEVELOPMENT_JOURNAL.md']:
 payload['Source/'+n]=(R/n).read_bytes()
name='VK-Planar-AGA';binary=(R/'build'/name).read_bytes();payload['AGA/'+name]=binary
payload['README.txt']=(R/'analysis/PLANAR_README.txt').read_bytes();payload['AGA/README.txt']=payload['README.txt']
payload['DEVELOPMENT_JOURNAL.md']=(R/'DEVELOPMENT_JOURNAL.md').read_bytes()
payload['read_performance.py']=(R/'tools/read_performance.py').read_bytes()
for report in ['planar-aga-verification.json','fixed-c2p-verification.json','planar-fast-overlay-verification.json','planar-costs-comparison.json','profile-VK-Planar-AGA.json','profile-VK-PlanarBaseline-AGA.json']:
 raw=(R/'analysis'/report).read_bytes();data=json.loads(raw)
 if report=='planar-aga-verification.json':assert data['binary_sha256']==sha(binary)
 if report=='profile-VK-Planar-AGA.json':assert data['sha256']==sha(binary)
 payload['Verification/'+report]=raw
args=['-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-DPERF_PROFILE=1','-DAGA_DIRECT_LOW=1','-DAGA_FIXED_C2P=1','-Fhunkexe','-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,'prototype/vk_live_aga.s']
with tempfile.TemporaryDirectory(dir='/tmp',prefix='vk-planar-') as tmp:
 root=Path(tmp)
 for n,d in payload.items():
  if n.startswith('Source/'):
   p=root/n[7:];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(d)
 subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),*args],cwd=root,check=True)
 assert (root/name).read_bytes()==binary
payload['Source/BUILD.txt']=('From Source with vasm on PATH (generated files/prepared assets included):\nvasmm68k_mot '+' '.join(args)+'\nRegenerating planar_stores.s requires Python sympy; building included assembly does not.\n').encode()
payload['SHA256SUMS.txt']=''.join(sha(d)+'  '+n+'\n' for n,d in sorted(payload.items())).encode()
out=R/'build/VK-Planar-AGA.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for n,d in payload.items():z.writestr(n,d)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  digest,n=line.split('  ',1);assert sha(z.read(n))==digest
assert sha(old.read_bytes())==oldsha
print(out,out.stat().st_size,sha(out.read_bytes()))
