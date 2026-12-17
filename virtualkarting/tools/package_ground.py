"""Package both candidates, verify reports, reproduce binaries from archived source."""
from pathlib import Path
import zipfile,hashlib,tempfile,subprocess,json
R=Path(__file__).resolve().parents[1]
sha=lambda d:hashlib.sha256(d).hexdigest()
old=R/'build/VK-Direct-AGA-Prototype.zip';oldsha=sha(old.read_bytes())
with zipfile.ZipFile(old) as z:
 payload={n:(R/n[7:]).read_bytes() if (R/n[7:]).is_file() else z.read(n) for n in z.namelist() if n.startswith('Source/') and n!='Source/BUILD.txt'}
for n in ['prototype/low_texture.s','tools/verify_ground_aga.py','tools/verify_ground_rtg.py','tools/verify_ground_kernels.py','tools/check_ground_texture.py','tools/profile_ground.py','tools/package_ground.py','tools/test_native_performance.py','tools/verify_frame_profile.py']:
 payload['Source/'+n]=(R/n).read_bytes()
commands=[]
for mode in ['AGA','RTG']:
 name='VK-Ground-'+mode;binary=(R/'build'/name).read_bytes();payload[mode+'/'+name]=binary
 payload[mode+'/README.txt']=(R/'analysis/GROUND_README.txt').read_bytes()
 for report in ['ground-'+mode.lower()+'-verification.json','profile-'+name+'.json','profile-VK-GroundBaseline-'+mode+'.json']:
  raw=(R/'analysis'/report).read_bytes();data=json.loads(raw)
  if 'Baseline' not in report:assert data.get('binary_sha256',data.get('sha256'))==sha(binary)
  payload['Verification/'+report]=raw
 args=['-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-DPERF_PROFILE=1',*(['-DAGA_DIRECT_LOW=1'] if mode=='AGA' else []),'-Fhunkexe','-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,'prototype/vk_live_'+mode.lower()+'.s']
 commands.append((name,args))
for report in ['ground-kernels-verification.json','ground-instructions.json']:
 payload['Verification/'+report]=(R/'analysis'/report).read_bytes()
payload['README.txt']=(R/'analysis/GROUND_README.txt').read_bytes()
payload['read_performance.py']=(R/'tools/read_performance.py').read_bytes()
with tempfile.TemporaryDirectory(dir='/tmp',prefix='vk-ground-') as tmp:
 root=Path(tmp)
 for n,d in payload.items():
  if n.startswith('Source/'):
   p=root/n[7:];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(d)
 for name,args in commands:
  subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),*args],cwd=root,check=True)
  assert (root/name).read_bytes()==(R/'build'/name).read_bytes(),name
payload['Source/BUILD.txt']=('From Source with vasm on PATH; prepared assets included:\n'+'\n'.join('vasmm68k_mot '+' '.join(args) for name,args in commands)+'\n').encode()
payload['SHA256SUMS.txt']=''.join(sha(d)+'  '+n+'\n' for n,d in sorted(payload.items())).encode()
out=R/'build/VK-Ground-AGA-RTG.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for n,d in payload.items():z.writestr(n,d)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  digest,n=line.split('  ',1);assert sha(z.read(n))==digest
assert sha(old.read_bytes())==oldsha
print(out,out.stat().st_size,sha(out.read_bytes()))
