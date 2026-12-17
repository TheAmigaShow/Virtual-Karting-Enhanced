"""Package the native moving-frame test with reproducible sources and evidence."""
from pathlib import Path
import hashlib
import zipfile
R = Path(__file__).resolve().parents[1]
readme = '''Virtual Karting - moving 1x1 AGA renderer test

This is a recorded race-state replay, NOT an interactive/playable replacement.

Requirements: AGA, 68030+, 2 MB Chip RAM and 8 MB Fast RAM recommended.
Extract RaceReplay anywhere, CD to that folder in an Amiga Shell, and run:
  VK-Race-Replay
No DH0: root placement, assigns, or external game data files are required.
The executable contains the test resources. Keep the original game unchanged.

The view should now MOVE. Thirteen states sampled from 72 original physics
updates are replayed, covering acceleration, steering both ways and braking.
The camera and HUD values come from the original game code executed against
the supplied WinUAE snapshot. Driving controls are not read during this test.
The off-track excursion is part of the controlled input sequence.

Each state is rendered on the Amiga CPU: new 320x200 ground samples, doubled
original sky artwork, and software-composited evolving HUD and cockpit.
The recovered scaled-object path is now integrated before HUD composition.
The recorded sequence has only off-screen object calls, so it will look much
like revision 1. Separate visible-placement tests verify the recovered object
image, clipping, flipping and overlapping draws; their reference is included.
Kalms C2P converts the frame into double-buffered AGA bitplanes.
Tab toggles PAL/NTSC; Esc quits and restores the OS display.
The short sequence also finishes automatically. It writes race-replay.planar
beside the executable for verification. No files are needed at DH0: root.

Verified with FS-UAE A1200/68030 and free AROS: native screen capture matches
a reference frame; final 64000 planar bytes match an independent oracle;
returns to DOS. The 13 frame renders also match an independent per-pixel CPU
oracle, with buffer guards intact and preserved registers unchanged.
This is not a frame-rate benchmark. Sound, interactive native physics/input,
menus/transitions, broader object-path coverage and the RTG screen backend remain.

Source and test evidence are included. Kalms C2P is public domain.
'''
files = {'RaceReplay/VK-Race-Replay':R/'build/VK-Race-Replay',
         'Reference/Native.png':R/'emulation/runtime/VK-Race-Replay-06.png',
         'Reference/Moving-frames.gif':R/'analysis/race-frame1x1.gif',
         'Reference/Native-verification.json':R/'analysis/native-race-replay-result.json',
         'Reference/CPU-verification.json':R/'analysis/race-frame1x1/report.json'}
for name in ['vk_race_replay.s','vk_display_integration.s','race_replay_adapter.s','race_frame1x1.s','row1x1.s','span1x1.s','hud_composite.s','cockpit_composite.s','preview_input.s','scaler1x1.s','include/lvo/exec_lib.i']:
    files['Source/prototype/'+name] = R/'prototype'/name
for name in ['race-object-images.bin','race-records.bin','race-layout.i','race-texture.bin','race-trig.bin','race-track-lut.bin','integration-hud-lut.bin','integration-cockpit-lut.bin','integration-palette.copper']:
    files['Source/build/'+name] = R/'build'/name
for name in ['normal/c2p1x1_8_c5_030.s','readme.txt']:
    files['Source/vendor/kalms-c2p/'+name] = R/'vendor/kalms-c2p'/name
files['Reference/Object-Fixture.png'] = R/'emulation/runtime/VK-Object-Fixture-09.png'
files['Reference/Object-Fixture-CPU.json'] = R/'analysis/object-bridge-fixtures/report.json'
files['Reference/Object-Fixture-Native.json'] = R/'analysis/native-object-fixture-result.json'
files['Reference/Scaler-verification.json'] = R/'analysis/scaler-verification.json'
out = R/'build/VK-Race-Replay-WinUAE-r2.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('RaceReplay/README.txt',readme)
    z.writestr('Source/BUILD.txt','From Source, with vasm on PATH:\nvasmm68k_mot -quiet -m68030 -Fhunkexe -kick1hunks -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o VK-Race-Replay prototype/vk_race_replay.s\n')
    hashes = []
    for name,path in files.items():
        data = path.read_bytes()
        z.writestr(name,data)
        hashes.append(hashlib.sha256(data).hexdigest()+'  '+name)
    z.writestr('SHA256SUMS.txt','\n'.join(hashes)+'\n')
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert z.read('RaceReplay/VK-Race-Replay') == (R/'build/VK-Race-Replay').read_bytes()
print(out, out.stat().st_size)
