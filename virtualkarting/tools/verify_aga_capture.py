"""Compare an isolated 1024x768 FS-UAE capture with all 320x200 source pixels.
This viewport geometry belongs to the checked-in emulator config, not the game.
"""
from pathlib import Path
import subprocess, sys, json
R = Path(__file__).resolve().parents[1]
source = Path(sys.argv[1]) if len(sys.argv)>1 else R/'emulation/runtime/AROS-AGA-Copper-15.png'
raw = subprocess.check_output(['convert', str(source), '-depth', '8', 'rgb:-'])
assert len(raw) == 1024*768*3
oracle = Path(sys.argv[2]) if len(sys.argv)>2 else R/'build/display-expected.ppm'
expected = oracle.read_bytes().split(b'\n', 3)[3]
origin_y = int(sys.argv[3]) if len(sys.argv)>3 else 128
errors = 0
for y in range(200):
    for x in range(320):
        rgb = expected[(y*320+x)*3:(y*320+x+1)*3]
        for dy in range(2):
            for dx in range(2):
                at = ((origin_y+y*2+dy)*1024+192+x*2+dx)*3
                errors += raw[at:at+3] != rgb
assert errors == 0, f'{errors} scaled pixels differ'
result = {'result':'PASS', 'source':str(source), 'source_pixels':64000,
          'screen_pixels_checked':256000, 'scale':2, 'viewport':[192,origin_y,640,400],
          'oracle':str(oracle), 'scope':'Native AGA preview; not integrated gameplay'}
(R/'emulation'/f'{source.stem}-result.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result))
