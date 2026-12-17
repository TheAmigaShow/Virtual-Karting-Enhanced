"""Ship exact ground-loop optimisation and runtime memory diagnostics."""
from pathlib import Path
import zipfile,hashlib,tempfile,subprocess,json
r=Path(__file__).resolve().parents[1];sha=lambda d:hashlib.sha256(d).hexdigest()
old=r/'build/VK-Scene-AGA-RTG.zip';oldsha=sha(old.read_bytes())
with zipfile.ZipFile(old) as z:
 payload={n:(r/n[7:]).read_bytes() if (r/n[7:]).is_file() else z.read(n) for n in z.namelist() if n.startswith('Source/') and n!='Source/BUILD.txt'}
for n in ['prototype/c2p_aligned.s','tools/verify_aligned_c2p.py','prototype/ground_fast.s','prototype/memory_profile.s','tools/read_memory_layout.py','tools/verify_memory_profile.py','tools/verify_sampler_kernels.py','tools/package_sampler.py']:
 payload['Source/'+n]=(r/n).read_bytes()
payload['README.txt']=(r/'analysis/SAMPLER_README.txt').read_bytes()
payload['DEVELOPMENT_JOURNAL.md']=(r/'DEVELOPMENT_JOURNAL.md').read_bytes()
for n in ['read_performance.py','read_scene_costs.py','read_memory_layout.py']:payload[n]=(r/'tools'/n).read_bytes()
for n in ['aligned-c2p-verification.json','sampler-kernels-verification.json','memory-profile-verification.json','vk-sampler-aga-instructions.json','sampler-aga-verification.json','sampler-rtg-verification.json','profile-VK-Sampler-AGA.json','profile-VK-Sampler-RTG.json','sampler-comparison.json']:
 payload['Verification/'+n]=(r/'analysis'/n).read_bytes()
commands=[]
with tempfile.TemporaryDirectory(dir='/tmp',prefix='vk-sampler-package-') as tmp:
 root=Path(tmp)
 for n,d in payload.items():
  if n.startswith('Source/'):
   p=root/n[7:];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(d)
 for mode in ['AGA','RTG']:
  name='VK-Sampler-'+mode;binary=(r/'build'/name).read_bytes();payload[mode+'/'+name]=binary
  payload[mode+'/README.txt']=payload['README.txt']
  flags=['-DAGA_DIRECT_LOW=1','-DAGA_FIXED_C2P=1'] if mode=='AGA' else []
  args=['-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-DPERF_PROFILE=1','-DSCENE_PROFILE=1','-DGROUND_FAST=1','-DMEMORY_PROFILE=1',*flags,'-Fhunkexe','-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,'prototype/vk_live_'+mode.lower()+'.s']
  subprocess.run([str(r/'toolchain/vasm/vasmm68k_mot'),*args],cwd=root,check=True)
  assert (root/name).read_bytes()==binary
  for report,key in [('sampler-'+mode.lower()+'-verification.json','binary_sha256'),('profile-'+name+'.json','sha256')]:assert json.loads(payload['Verification/'+report])[key]==sha(binary)
  commands.append('vasmm68k_mot '+' '.join(args))
payload['Source/BUILD.txt']=('From Source with vasm on PATH; generated files/assets included:\n'+'\n'.join(commands)+'\nParity tests require preserved baseline executables.\n').encode()
payload['SHA256SUMS.txt']=''.join(sha(d)+'  '+n+'\n' for n,d in sorted(payload.items())).encode()
out=r/'build/VK-Sampler-AGA-RTG.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for n,d in payload.items():z.writestr(n,d)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  digest,n=line.split('  ',1);assert sha(z.read(n))==digest
assert sha(old.read_bytes())==oldsha
print(out,out.stat().st_size,sha(out.read_bytes()))
