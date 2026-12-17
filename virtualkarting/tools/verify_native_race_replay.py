"""Check the completed native replay's final bitplanes and captured screen."""
from pathlib import Path
import sys
import hashlib
import json
import subprocess
R = Path(__file__).resolve().parents[1]
fixture = '--fixture' in sys.argv
folder = 'ObjectFixture' if fixture else 'RaceReplay'
reference = 'object-bridge-fixtures' if fixture else 'race-frame1x1'
name = 'VK-Object-Fixture' if fixture else 'VK-Race-Replay'
final_tick = 903 if fixture else 71
raw = (R/f'analysis/{reference}/frame-{final_tick:03}.chunky').read_bytes()
expected = bytearray(64000)
for plane in range(8):
    for i in range(8000):
        expected[plane*8000+i] = sum(((raw[i*8+k]>>plane)&1)<<(7-k) for k in range(8))
actual = (R/f'emulation/dh0/{folder}/race-replay.planar').read_bytes()
assert actual == expected
assert (R/f'emulation/dh0/{folder}/display-returned.txt').read_text().strip() == 'returned'
path = R/f'emulation/runtime/{name}-06.png'
capture = subprocess.check_output(['convert',str(path),'-crop','640x400+192+128','+repage','-filter','point','-resize','320x200!','-depth','8','rgb:-'])
matches = [p.name for p in (R/f'analysis/{reference}').glob('*.ppm') if p.read_bytes().split(b'\n',3)[3] == capture]
assert matches, 'Native capture does not match a composited reference frame'
report = dict(final_frame=final_tick,planar_bytes=len(actual),independent_planar_oracle='exact',returned_to_dos=True,
              sha256=hashlib.sha256(actual).hexdigest(),captures={str(path.relative_to(R)):matches},
              scope=('Native 68030 AGA visible scaled-object placement fixtures; not gameplay' if fixture else 'Native 68030 AGA rendering of 13 recorded race states with object submission; no interactive driving'))
(R/('analysis/native-object-fixture-result.json' if fixture else 'analysis/native-race-replay-result.json')).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
