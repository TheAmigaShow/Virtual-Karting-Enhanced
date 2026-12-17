"""Package the isolated direct RTG prototype without replacing the R6 milestone."""
from pathlib import Path
import hashlib
import json
import zipfile

R = Path(__file__).resolve().parents[1]
name = 'VirtualKarting-RTG-Direct-Experimental'
payload = {
    'VirtualKarting-RTG': (R / 'build/VirtualKarting-RTG').read_bytes(),
    'VirtualKarting-RTG.info': (R / 'build/VirtualKarting-RTG.info').read_bytes(),
    'VK-Intro-RTG': (R / 'build/VK-Direct-RTG-Experimental').read_bytes(),
    'README.txt': (R / 'analysis/RTG_DIRECT_README.txt').read_bytes(),
}
assert b'DH0:DirectLibs/' not in payload['VK-Intro-RTG']
assert b'Picasso96API.library\0' in payload['VK-Intro-RTG']
assert b'cybergraphics.library\0' in payload['VK-Intro-RTG']
archive = R / 'build' / (name + '.zip')
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, 9) as z:
    for filename, data in payload.items():
        z.writestr(name + '/' + filename, data)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and len(z.namelist()) == len(payload)
    for filename, data in payload.items():
        assert z.read(name + '/' + filename) == data
milestone = R / 'milestones/2026-12-11-rtg-r6-composition'
for filename in ['VK-Intro-AGA', 'VK-Viewport-RTG-Internal']:
    assert (R / 'build' / filename).read_bytes() == (milestone / filename).read_bytes()
report = {
    'archive': str(archive.relative_to(R)),
    'bytes': archive.stat().st_size,
    'sha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
    'files': {k: hashlib.sha256(v).hexdigest() for k, v in payload.items()},
    'source_included': False,
    'test_library_path_included': False,
    'milestone_binaries_unchanged': True,
}
(R / 'analysis/rtg-direct-package.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
