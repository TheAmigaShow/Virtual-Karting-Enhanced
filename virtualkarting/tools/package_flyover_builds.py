"""Package the original-camera-script prelude, explicitly not a normal-startup port."""
from pathlib import Path
import zipfile,hashlib
R=Path(__file__).resolve().parents[1]
readme='''Virtual Karting - 1x1 flyover prelude development preview

Run VK-Flyover-AGA or VK-Flyover-RTG from any local folder. Assets are embedded.
AGA also updates hardware bitplane pointers during vertical blank to avoid
writing into a buffer the Copper still has selected.

This runs the original selected track's recorded flyover controls through the
new renderer for 1825 simulation ticks (about 36.5 seconds at 50 Hz), then
restores and resumes the same saved race used by revision 3. This is NOT normal
race initialization: original menus, track selection, fresh race startup and
audio remain unintegrated. Revision 3 remains the separate saved-race release.

The actual intro flyover uses the original perspective camera script. All four
affine overview variants are also integrated and CPU-tested, but this automatic
prelude does not select them. Scripted camera movement is not a fabricated path.
HUD and cockpit are hidden during the prelude and restored with the saved race.

Controls: Esc quits at any point. Tab switches PAL/NTSC on AGA. After the
flyover: Up accelerates, Down brakes, Left/Right steer. RTG keeps its private
320x200 screen and transparent mouse pointer. No skip-flyover key in this preview.

Requirements: 68030+, AGA or RTG as appropriate; 2 MB Chip and 8 MB Fast RAM
recommended. RTG requires graphics.library v40 and an available 320x200 8-bit
mode. 040/060 and real-hardware cache behaviour are not yet validated.
The prelude keeps approximately 2 MB of additional backup state for restoration.
State copies occur only at phase boundaries, not once per frame.

On exit diagnostic files are written beside the program, including live-trace.bin
and race-replay.planar (AGA), or live-rtg.chunky/rtg-status.bin (RTG).
Native AROS checks cover flyover, transition, driving and Esc; see Verification.
The included source rebuilds the supplied binaries. Kalms C2P is public domain.
'''
files={}
for mode in ['AGA','RTG']:files['Flyover/VK-Flyover-'+mode]=R/'build'/('VK-Flyover-'+mode)
for name in ['affine1x1-verification.json','live-affine-verification.json','flyover-transition-verification.json','native-flyover-aga-verification.json','native-flyover-rtg-verification.json','native-flyover-aga-capture.json']:
 files['Verification/'+name]=R/'analysis'/name
sources=['vk_live_aga.s','vk_live_rtg.s','vk_display_integration.s','live_race_adapter.s','live_tick_bridge.s','live_clock.s','live_sky.s','sky_direct.s','live_affine.s','affine1x1.s','live_flyover.s','hud_sprite2.s','driving_input.s','preview_input.s','race_frame1x1.s','row1x1.s','span1x1.s','scaler1x1.s','hud_composite.s','cockpit_composite.s','include/lvo/exec_lib.i']
for name in sources:files['Source/prototype/'+name]=R/'prototype'/name
for name in ['live_snapshot.i','snapshot_chip.bin','snapshot_fast.bin','race-layout.i','race-track-lut.bin','integration-hud-lut.bin','integration-cockpit-lut.bin','integration-palette.copper','integration-palette.rgb','rtg-palette32.bin']:
 files['Source/build/'+name]=R/'build'/name
for name in ['normal/c2p1x1_8_c5_030.s','readme.txt']:files['Source/vendor/kalms-c2p/'+name]=R/'vendor/kalms-c2p'/name
out=R/'build/VK-Flyover-AGA-RTG-Preview.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('Flyover/README.txt',readme)
 z.writestr('Source/BUILD.txt','From Source, with vasm on PATH:\n'+''.join(f'vasmm68k_mot -quiet -m68030 -DSTARTUP_FLYOVER=1 -Fhunkexe -kick1hunks -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o VK-Flyover-{m} prototype/vk_live_{m.lower()}.s\n' for m in ['AGA','RTG']))
 sums=[]
 for name,p in files.items():
  data=p.read_bytes();z.writestr(name,data);sums.append(hashlib.sha256(data).hexdigest()+'  '+name)
 z.writestr('SHA256SUMS.txt','\n'.join(sums)+'\n')
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(out,out.stat().st_size)
