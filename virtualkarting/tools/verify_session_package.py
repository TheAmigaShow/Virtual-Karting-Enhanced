"""Extract packaged sources, assemble both backends, and compare every byte."""
from pathlib import Path
import zipfile,tempfile,subprocess,hashlib,json
R=Path(__file__).resolve().parents[1];zpath=R/'build/VK-Session-AGA-RTG-Preview.zip';report=[]
with tempfile.TemporaryDirectory(prefix='vk-session-package-',dir='/tmp') as tmp:
 with zipfile.ZipFile(zpath) as z:z.extractall(tmp)
 source=Path(tmp)/'Source'
 for mode in ['AGA','RTG']:
  out=source/('VK-Session-'+mode)
  subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-Fhunkexe','-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o',str(out),'prototype/vk_live_'+mode.lower()+'.s'],cwd=source,check=True)
  expected=(Path(tmp)/'Session'/('VK-Session-'+mode)).read_bytes();actual=out.read_bytes();assert actual==expected
  proof=json.loads((Path(tmp)/'Verification'/f'native-session-{mode.lower()}-smoke.json').read_text())
  assert proof['binary_sha256']==hashlib.sha256(expected).hexdigest(),'Native report is not from packaged binary'
  report.append(dict(mode=mode,bytes=len(actual),sha256=hashlib.sha256(actual).hexdigest(),rebuild='byte-identical',native_test='same binary hash'))
print(report)
(R/'analysis/session-package-verification.json').write_text(json.dumps(report,indent=2)+'\n')
