"""Package the verified standalone preview for the user's WinUAE setup."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json,hashlib
R=Path(__file__).resolve().parents[1]
readme='''Virtual Karting - experimental 1x1 AGA renderer preview

This is a standalone rendering test, NOT a playable game patch.
It renders a captured original-game scene at 320x200, using new horizontal
and vertical samples, then Kalms' 68030 C2P and an eight-bitplane AGA screen.
No black display mask is applied. Texture detail/dithering in the original
art remains. The palette is still a candidate reconstruction.

Run in your WinUAE setup:
1. Use an AGA machine with a 68030 CPU. The verified local configuration has
   2 MiB Chip RAM, 8 MiB Fast RAM, JIT off and MMU off. FPU is not required.
2. Extract the Preview folder anywhere on an Amiga drive. Keep
   VK-1x1-Preview and preview.state together in that folder.
3. In an AmigaDOS Shell, CD to that folder and run:
      VK-1x1-Preview
   You can also launch it by its full path from another directory.
   It finds preview.state beside the executable using PROGDIR:.
4. It renders once, displays the fixed scene for 1800 vertical blanks
   (about 36 seconds under PAL), then restores the previous screen and exits.
   Press Tab to toggle PAL 50 Hz / NTSC 60 Hz; the image stays 320x200.
   There is no animation or driving control in this preview.
   output.planar is written beside the executable for verification.

Revision 2: executable-relative file paths; Tab PAL/NTSC switching;
corrected signed texture addressing. The thin horizontal line came from
inheriting the original ADD.W calculation: at a 64 KiB boundary it selected
a texture row 128 rows away. The new sampling path wraps the signed address
across the complete 512x1024 texture instead. That removes the line in the
verified native output. Original game files are unchanged.

Use your existing boot ROM/OS setup; no ROM is included in this archive.

Verified locally under FS-UAE + the built-in AROS replacement ROM on 68030:
- The legacy sampler matched all 14,080 captured original ground samples.
- The corrected sampler intentionally changes 253 samples affected by wrapping.
- Every new ground pixel matches an independent full-texture wrap oracle.
- Native rendering + C2P produces all 64,000 expected planar bytes.
- PAL and NTSC captures both match all 256,000 scaled reference pixels.
- The program returns to DOS and restores the previous OS view.

Limits:
This renders a fixed captured camera and track, plus the captured sky gradient.
Objects, HUD, alternate renderer modes, live game integration and RTG output
remain unfinished. This is not an FPS benchmark. The complete new renderer
has not been verified on 68040/68060; its 64-bit division needs particular
review for 68060 hardware takeover. Earlier C2P-only tests passed on all three.
Original game files are not patched by this preview.

Sources are included under Sources. With a vasm m68k Motorola assembler,
run from Sources (using the appropriate executable path):
  vasmm68k_mot -quiet -m68030 -Fhunkexe -kick1hunks -Iprototype/include \
    -Ivendor/kalms-c2p -o VK-1x1-Preview prototype/vk_1x1_preview.s
The large BSS warning concerns Kickstart 1.x; the tested AROS/A1200 target
loads it successfully. Kalms C2P provenance/license is in its included readme.
'''
files={
 'Preview/VK-1x1-Preview':'build/VK-1x1-Preview',
 'Preview/preview.state':'build/preview.state',
 'Expected-scene.png':'analysis/captured-preview-1x1.png',
 'AROS-screenshot.png':'emulation/runtime/VK-1x1-Preview-15.png',
 'Verification.json':'emulation/native-preview-result.json',
}
for path in ['prototype/vk_1x1_preview.s','prototype/row1x1.s','prototype/span1x1.s','prototype/preview_input.s','prototype/include/lvo/exec_lib.i','vendor/kalms-c2p/normal/c2p1x1_8_c5_030.s','vendor/kalms-c2p/readme.txt','build/display-palette.copper']:
    files['Sources/'+path]=path
manifest={name:hashlib.sha256((R/path).read_bytes()).hexdigest() for name,path in files.items()}
dest=R/'build/VK-1x1-Preview-WinUAE-r2.zip'
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
    z.writestr('START-HERE.txt',readme)
    z.writestr('SHA256.json',json.dumps(manifest,indent=2)+'\n')
    for name,path in files.items():z.write(R/path,name)
with ZipFile(dest) as z:
    assert z.testzip() is None
    for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
print(f'{dest}: {dest.stat().st_size} bytes; archive and hashes verified')
