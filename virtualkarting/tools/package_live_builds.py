"""Package tested interactive saved-race builds; explicitly not a full-game port."""
from pathlib import Path
import zipfile,hashlib
R=Path(__file__).resolve().parents[1]
readme='''Virtual Karting - interactive saved-race builds r3 (68030)

These builds now run the original physics with live keyboard input. They are
NOT recorded playback. They start from the supplied race snapshot every launch.
They are experimental saved-race builds, not a completed full-game replacement:
original menus/track selection, normal race startup and audio are not integrated.
Audio/DMA/interrupt register writes are isolated in scratch memory. No ROM is
included. Keep the original game unchanged.

Extract Interactive anywhere. CD to that folder in an Amiga Shell and run:
  VK-Live-AGA   (AGA display, Kalms 1x1 C2P)
  VK-Live-RTG   (native 320x200 indexed graphics-card screen)

Controls:
  Up: accelerate; Down: brake; Left/Right: steer.
  Esc: quit to DOS and restore the OS display.
  Tab: PAL/NTSC toggle in AGA only. RTG keeps its selected mode.

AGA: 68030, AGA, 2 MB Chip RAM, 8 MB Fast RAM recommended.
RTG: 68030, graphics.library v40 (Kickstart 3.1+), an installed RTG driver and
an available 320x200 mode with at least 8-bit depth. An 8-bit mode is requested.
AROS UAE graphics and foreign/RTG display IDs are recognized. No specific
CyberGraphX library is required for the graphics.library presentation path.
68040/68060 and real-hardware instruction-cache behavior have not been verified.

All game assets used by these tests are embedded. No DH0: root files or assigns
are required. Do not install these over VK or its WHDLoad slave.
On quit, diagnostics are written beside the executable: live-trace.bin plus
race-replay.planar (AGA), or live-rtg.chunky and rtg-status.bin (RTG).
RTG also writes rtg-modes.bin for mode-selection diagnosis. A nonzero RTG status
means initialization failed: 1=Intuition, 2=graphics library, 3=320x200 mode,
4=screen opening, 5=full-screen window. Status 0 followed by 64000 means normal exit after drawing.

Rendering: newly sampled 320x200 ground and recovered scaled-object path,
original sky art enlarged 2x, software HUD/cockpit, original physics/camera.
Only the recovered perspective race path is covered. At most 32 scaled-object
submissions are collected per frame. Physics is scheduled at 50 Hz, with at most
8 catch-up ticks after a stall. Both outputs use one WaitTOF per presented frame.
Original timing calibration and full-game transitions remain outside this build.

Revision 3: RTG uses a private, non-draggable, exclusive custom screen with
an active borderless full-screen window and a transparent pointer. The window
and its pointer are released before closing the screen. AGA is unchanged from r2.

Revision 2: direct sky sampling preserves the original nonlinear bend. Two
legacy sky rows are retained for exact previous-frame edge behaviour. Flat sky
bands and exceptional horizon cases retain compatible legacy handling. The
full-screen palette remap and discarded original ground pass are removed.
AGA shutdown explicitly restores the OS Copper pointer; please retest Esc in
WinUAE, where the previous build crashed. Native AROS exit tests are separate.
Instruction-count improvements are measurements of CPU work, not guaranteed FPS.

Validation: 2,000 relocated ticks match original physics/camera/legacy frames
and HUD data. Native AROS keyboard tests passed on both outputs; exact replay of
the native key traces through the executable matches the final frame output,
with hardware addresses unmapped in the verifier. Esc restores DOS. See included
verification JSON files. This is not a frame-rate or all-race-state guarantee.

Kalms C2P is public domain; source/readme included.
'''
files={}
for name in ['VK-Live-AGA','VK-Live-RTG']:files['Interactive/'+name]=R/'build'/name
for name in ['native-live-aga-verification.json','native-live-rtg-verification.json','snapshot-relocation-verification.json','live-input-verification.json','live-sky-verification.json','sky-direct-verification.json','live-clock-verification.json','aga-performance-verification.json','c2p-memory-traffic.json']:
 files['Verification/'+name]=R/'analysis'/name
for name in ['VK-Live-AGA-10.png','VK-Live-RTG-10.png']:files['Reference/'+name]=R/'emulation/runtime'/name
for name in ['vk_live_aga.s','vk_live_rtg.s','vk_display_integration.s','live_race_adapter.s','live_tick_bridge.s','live_clock.s','live_sky.s','sky_direct.s','hud_sprite2.s','driving_input.s','preview_input.s','race_frame1x1.s','row1x1.s','span1x1.s','scaler1x1.s','hud_composite.s','cockpit_composite.s','include/lvo/exec_lib.i']:
 files['Source/prototype/'+name]=R/'prototype'/name
for name in ['live_snapshot.i','snapshot_chip.bin','snapshot_fast.bin','race-layout.i','race-track-lut.bin','integration-hud-lut.bin','integration-cockpit-lut.bin','integration-palette.copper','integration-palette.rgb','rtg-palette32.bin']:
 files['Source/build/'+name]=R/'build'/name
for name in ['normal/c2p1x1_8_c5_030.s','readme.txt']:files['Source/vendor/kalms-c2p/'+name]=R/'vendor/kalms-c2p'/name
out=R/'build/VK-Interactive-AGA-RTG-WinUAE-r3.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('Interactive/README.txt',readme)
 z.writestr('Source/BUILD.txt','From Source, with vasm on PATH:\nvasmm68k_mot -quiet -m68030 -Fhunkexe -kick1hunks -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o VK-Live-AGA prototype/vk_live_aga.s\nvasmm68k_mot -quiet -m68030 -Fhunkexe -kick1hunks -Iprototype -o VK-Live-RTG prototype/vk_live_rtg.s\n')
 sums=[]
 for name,p in files.items():
  data=p.read_bytes();z.writestr(name,data);sums.append(hashlib.sha256(data).hexdigest()+'  '+name)
 z.writestr('SHA256SUMS.txt','\n'.join(sums)+'\n')
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(out,out.stat().st_size)
