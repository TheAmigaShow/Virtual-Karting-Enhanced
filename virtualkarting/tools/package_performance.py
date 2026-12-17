from pathlib import Path
import zipfile,hashlib,tempfile,subprocess,json
R=Path(__file__).resolve().parents[1]
with zipfile.ZipFile(R/'build/VK-Resolution-AGA-RTG-Prototype.zip') as z:
 payload={n:(R/n[7:]).read_bytes() if (R/n[7:]).is_file() else z.read(n) for n in z.namelist() if n.startswith('Source/') and n!='Source/BUILD.txt'}
for n in ['prototype/frame_profile.s','tools/build_performance.py','tools/verify_performance.py','tools/test_native_performance.py','tools/read_performance.py','tools/verify_frame_profile.py','tools/package_performance.py']:
 payload['Source/'+n]=(R/n).read_bytes()
payload['Source/Baseline/scene_low.s']=(R/'work/performance-baseline/scene_low.s').read_bytes()
payload['README.txt']=(R/'analysis/PERFORMANCE_README.txt').read_bytes()
payload['read_performance.py']=(R/'tools/read_performance.py').read_bytes()
variants=[('AGA-Baseline','VK-PerfBaseline-AGA','AGA'),('AGA-Candidate','VK-Performance-AGA','AGA'),('RTG-Candidate','VK-Performance-RTG','RTG')]
for folder,name,mode in variants:
 payload[folder+'/'+name]=(R/'build'/name).read_bytes()
 report=(R/'analysis'/('profile-'+name+'.json')).read_bytes()
 assert json.loads(report)['sha256']==hashlib.sha256(payload[folder+'/'+name]).hexdigest()
 payload['Verification/profile-'+name+'.json']=report
payload['Verification/performance-verification.json']=(R/'analysis/performance-verification.json').read_bytes()
with tempfile.TemporaryDirectory(dir='/tmp',prefix='vk-performance-') as tmp:
 root=Path(tmp)
 for n,d in payload.items():
  if n.startswith('Source/'):
   p=root/n[7:];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(d)
 current=(root/'prototype/scene_low.s').read_bytes()
 commands=[]
 for folder,name,mode in variants:
  (root/'prototype/scene_low.s').write_bytes(payload['Source/Baseline/scene_low.s'] if 'Baseline' in name else current)
  args=['-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-DPERF_PROFILE=1','-Fhunkexe','-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',name,'prototype/vk_live_'+mode.lower()+'.s']
  subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),*args],cwd=root,check=True)
  assert (root/name).read_bytes()==payload[folder+'/'+name]
  commands.append('vasmm68k_mot '+' '.join(args))
payload['Source/BUILD.txt']=('Build from Source with vasm on PATH. Prepared assets included.\nFor the baseline command ONLY, substitute Baseline/scene_low.s for prototype/scene_low.s. Restore the candidate file for other commands.\n'+'\n'.join(commands)+'\n').encode()
payload['SHA256SUMS.txt']=''.join(hashlib.sha256(d).hexdigest()+'  '+n+'\n' for n,d in sorted(payload.items())).encode()
out=R/'build/VK-Performance-Diagnostics.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for n,d in payload.items():z.writestr(n,d)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(out,out.stat().st_size)
