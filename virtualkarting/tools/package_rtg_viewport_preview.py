"""Runtime-only experimental preview, isolated from the preserved milestones."""
from pathlib import Path
import shutil,zipfile,hashlib,json
R=Path(__file__).resolve().parents[1];folder=R/'build/VirtualKarting-RTG-Viewport-Preview-R6';folder.mkdir(exist_ok=True)
for src,dst in [('VK-Viewport-RTG-Internal','VK-Intro-RTG'),('VirtualKarting-RTG','VirtualKarting-RTG'),('VirtualKarting-RTG.info','VirtualKarting-RTG.info')]:shutil.copyfile(R/'build'/src,folder/dst)
(folder/'README.txt').write_text('''Virtual Karting Enhanced - RTG viewport preview
11 December 2026 - experimental, runtime files only

Extract into its own drawer. Keep your existing AGA/RTG milestone separately.
Double-click VirtualKarting-RTG, or run it from the Shell. All files stay local
to this drawer; nothing needs copying to DH0: root. VK-Intro-RTG is the preview
payload name expected by the Workbench launcher, not the old milestone binary.

Requires 68030+, AGA-era AmigaOS graphics.library v40 and asl.library v38 or
newer, an RTG driver, and available indexed 8-bit RTG modes. Recommend 32 MB
Fast RAM for higher resolutions; the game and prepared assets use Fast RAM.
The ASL requester offers a 320x200 compatibility/fast mode plus eligible
native modes from 320x240 through 1920x1200. Select 320x200 to retain the old
optimised renderer. Other modes use 68030 ground, sky and flyover spans while
rendering all selected rows, preserving the native scene projection.
Higher/wider modes now use variable-width 68030 ground, sky and affine spans,
with a translated ground texture cache. Odd edges retain exact scalar handling. The 320x200 compatibility
path is unchanged; 320x256 does not stretch a 320x200 gameplay buffer.
16/24/32-bit screen formats are not supported in this preview.

At 320x200 gameplay uses the previous renderer and uploads its buffer directly.
Pixel parity verified across all tracks/views/sampling modes; render dispatch
has negligible overhead. Fixed-state AROS render timings returned to about
4.2ms in cockpit 1x1 and 2.4ms in 2x2 (not real-machine/WinUAE FPS).

R6 adds specialised object sampling and HUD/player assembly composition for
320x240 and 320x256. Artwork, clipping, transparency and projection match R5.
The 320x200 compatibility renderer is retained.

Palette-changing screen transitions now prepare pixels offscreen, hide with
black, upload, and reveal the matching palette. This fixes an identified
palette-before-pixels flash; no extra wait is added to steady gameplay. It is
a brief black transition, not a reconstruction of original fade effects.

HUD artwork is unscaled in 320x200, 320x240 and 320x256: one source pixel per
output pixel, including in 2x2 gameplay. Higher-resolution HUD scaling is retained.
Player/cockpit artwork is also unscaled at these three 320-wide modes, centred
horizontally and anchored relative to the bottom edge. Higher-resolution player
scaling and menu/title presentation are unchanged.

Higher-resolution gameplay renders at the chosen dimensions, with wider horizontal coverage in
widescreen. The vertical framing stays fixed. Title/menus retain 4:3 proportions
with true-black borders. HUD groups and all 15 player poses are prepared in RAM
at startup, then copied without runtime resampling. Timer/prompts stay centred;
outer HUD groups follow the edges. Both 1x1 and solid 2x2 gameplay are available.

Existing controls apply: 1 = full resolution, 2 = solid 2x2; M = menu;
Return = select/skip flyover; R = restart; Esc = quit to Workbench.
The existing arrow-key driving controls and joystick handling are retained.

Validation: compiled 68030 rendering tests plus local AROS screen/gameplay tests
include 576 object cases, HUD/cockpit clipping and transparency checks, and
paired native benchmark runs at 320x240/256. Player artwork has independent pixel
and target-CPU checks; see the accompanying chat for gameplay smoke-test scope.
The local AROS test executable bypassed ASL because its minimal ROM lacks that
library. THIS PACKAGE does not bypass ASL: it uses the normal mode requester.
Full requester-to-race integration still needs testing on your WinUAE setup.

Still in progress:
- Persistent disk cache and startup preparation of all menu/title bitmaps.
  Bitmap frames currently scale during presentation; no cache file is used yet.
- Audit of original object submission/culling beyond the old viewport.
- Complete race-finish/results and unusual-camera regression coverage.
- Combined AGA PAL/NTSC + RTG launcher. This package is RTG only.
- Performance instrumentation for the new renderer. Existing scene timing
  files are not valid comparisons with milestone render timings yet.

See the accompanying chat for controlled emulator benchmark results. These
are not physical 68030 or WinUAE FPS measurements.
Settings, records and diagnostic files may be written to this preview drawer.
''')
archive=R/'build/VirtualKarting-RTG-Viewport-Preview-R6.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,9) as z:
 for name in ['VirtualKarting-RTG','VirtualKarting-RTG.info','VK-Intro-RTG','README.txt']:
  z.write(folder/name,f'{folder.name}/{name}')
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len(z.namelist())==4
 assert z.read(f'{folder.name}/VK-Intro-RTG')==(R/'build/VK-Viewport-RTG-Internal').read_bytes()
report={'archive':str(archive.relative_to(R)),'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'files':4,'source_included':False,'native_test_bypass_included':False}
(R/'analysis/rtg-viewport-preview-package.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
