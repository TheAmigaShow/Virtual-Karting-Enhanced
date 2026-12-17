"""Verify the output of the native captured-scene sampler/C2P executable."""
from pathlib import Path
import hashlib,json,subprocess,sys,os
R=Path(__file__).resolve().parents[1]
test_dir=R/'emulation/dh0'/os.environ.get('VK_TEST_FOLDER','Tests')
chunky=(R/'build/captured-preview-1x1.chunky').read_bytes()
expected=bytearray(64000)
for i,pixel in enumerate(chunky):
    for bit in range(8):expected[bit*8000+i//8]|=((pixel>>bit)&1)<<(7-i%8)
actual=(test_dir/'output.planar').read_bytes()
assert actual==expected, 'Native sampler + C2P output differs'
assert (test_dir/'display-returned.txt').exists(), 'Preview has not returned to DOS'
subprocess.run([sys.executable,str(R/'tools/verify_aga_capture.py'),str(R/'emulation/runtime/VK-1x1-Preview-15.png'),str(R/'analysis/captured-preview-1x1.ppm')],check=True)
result={'result':'PASS','cpu':'68030','native_planar_bytes':len(actual),'sha256':hashlib.sha256(actual).hexdigest(),'returned_to_dos':True,'scope':'Captured-scene perspective rendering and AGA display; no playable game integration'}
(R/'emulation/native-preview-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
