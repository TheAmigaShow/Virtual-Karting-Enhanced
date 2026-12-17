"""Package the unchanged controller milestone as a minimal AROS boot HDF."""
from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

R = Path(__file__).resolve().parents[1]
stage = R / 'work/hdf-stage'
stage.mkdir(parents=True, exist_ok=True)
image = R / 'build/VirtualKarting-AROS.hdf'
xdftool = R / '.venv/bin/xdftool'
expected = {
    'AGA': '3a9e6d60d21b5b436af1858fc85e3cf449da32a70ebf2798c0d1a6beee2e0f71',
    'RTG': '2f9937d1c4b3a214a6b8d6d144f4dcacb495921033736c9e55cf66f1603528cc',
}
startup = '''; Minimal boot disk for the AROS replacement ROM.
CD SYS:VirtualKarting
VK-Controls-AGA
Echo "Virtual Karting has exited."
Echo "Type VK-Controls-AGA to play again."
Echo "With RTG configured, type VK-Controls-RTG instead."
'''
(stage / 'Startup-Sequence').write_text(startup)

def xdf(*args):
    return subprocess.run([str(xdftool), str(image), *args], check=True,
                          capture_output=True, text=True).stdout

# Create fresh rather than retaining any records from an earlier test.
image.unlink(missing_ok=True)
xdf('create', 'chs=1024,1,32', '+', 'format', 'VirtualKarting', 'DOS1',
    '+', 'boot', 'install', '+', 'makedir', 'S', '+', 'makedir', 'VirtualKarting')
xdf('write', str(stage / 'Startup-Sequence'), 'S/Startup-Sequence')
for backend, digest in expected.items():
    binary = R / 'build' / f'VK-Controls-{backend}'
    assert hashlib.sha256(binary.read_bytes()).hexdigest() == digest
    xdf('write', str(binary), f'VirtualKarting/{binary.name}')
    extracted = stage / binary.name
    xdf('read', f'VirtualKarting/{binary.name}', str(extracted))
    assert extracted.read_bytes() == binary.read_bytes()
xdf('write', str(R / 'analysis/CONTROLS_README.txt'), 'VirtualKarting/Controls.txt')
xdf('write', str(R / 'analysis/HDF_README.txt'), 'ReadMe.txt')
print(xdf('fsck'))
print(xdf('list'))
assert image.stat().st_size == 16 * 1024 * 1024
report = dict(image=str(image.relative_to(R)), bytes=image.stat().st_size,
              sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
              format='Plain DOS1 FFS, no RDB', cylinders=1024, heads=1,
              sectors=32, block_size=512, reserved_blocks=2,
              binary_sha256=expected, binaries_extracted_and_verified=True)
(R / 'analysis/hdf-package-verification.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report, indent=2))

# Keep the download small: the empty space and embedded data compress well.
archive = R / 'build/VirtualKarting-AROS-HDF.zip'
readme = R / 'analysis/HDF_README.txt'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.write(image, image.name)
    z.write(readme, 'ReadMe.txt')
    z.writestr('SHA256SUMS.txt', ''.join(
        f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {name}\n'
        for path, name in [(image, image.name), (readme, 'ReadMe.txt')]))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert z.read(image.name) == image.read_bytes()
print(f'{archive}: {archive.stat().st_size} bytes')
