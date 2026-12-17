"""Package the native selection/fresh-race/audio development preview."""
from pathlib import Path
import zipfile,hashlib
R=Path(__file__).resolve().parents[1]
readme='''Virtual Karting - native session development preview

Run VK-Session-AGA or VK-Session-RTG from any local folder. Assets are embedded.
This preview opens directly at the original kart selector, then track selector.
Both 100cc/125cc classes and Beginner/Advanced/Expert tracks are available.
The selected track's original flyover uses the new 1x1 renderer, then starts a
fresh race with the original rolling start, countdown, opponents and HUD.

Controls
  Selectors: Left/Right to choose; Return or Space to confirm.
  Flyover: Return/Space skips to the fresh race.
  Driving: Up accelerates, Down brakes, Left/Right steer.
  R: restart the current race at the grid (without another flyover).
  M: return to kart/track selection.
  Results: R or Return restarts; M returns to selection.
  Esc: quit to DOS at any point.
  AGA only: Tab switches PAL/NTSC. Physics stays fixed at 50 Hz.

The original lap, time allowance and finish logic drives a simple native results
panel showing position, completed laps, race time and best lap. Original engine,
opponent, tyre, collision, best-lap and off-track samples play through audio.device.
Audio allocation is nonblocking; if the channels are unavailable the game remains
usable silently. Audio requests are stopped and released when quitting.

Scope and remaining work
This is a development preview, not a finished replacement for every original
mode. The original main menu, qualifying/options and persistent records are not
yet exposed. A complete driven five-lap race and listening quality still need
WinUAE testing. Controlled finish/lap branch checks are not a substitute for that.
The startup image still contains relocated original engine state; new race,
track/class resources and opponents are reset explicitly.

Display and requirements
True 320x200 gameplay on both backends. Original selection artwork and palettes
are preserved. AGA uses Kalms 030 C2P and double buffering. RTG uses a private,
exclusive 320x200 8-bit screen with a transparent pointer. One gameplay C2P or
WriteChunkyPixels presentation per frame; no extra gameplay screen copy.

68030+, AGA or RTG as appropriate; 2 MB Chip and 8 MB Fast recommended.
RTG requires graphics.library v40 and an available 320x200 8-bit display mode.
040/060 and real-hardware/cache compatibility remain unverified.

Native AROS tests cover selection, driving, restart/menu, sound and Esc.
CPU checks cover all six combinations, all three complete flyovers, countdown,
restart, timeout and controlled best-lap/fifth-lap finish branches. AGA and RTG
sampled pixels match. Audio request parameters match the original sample tables;
a native RTG sound capture confirms output and idle silence.

Diagnostics written beside the executable on exit:
  live-trace.bin, session-status.bin
  AGA: race-replay.planar
  RTG: live-rtg.chunky, rtg-status.bin
session-status.bin contains eight big-endian 32-bit values: phase, track index,
class (0=100cc,1=125cc), lap index, race ticks, audio open result (0=success),
period/volume update count, effect sequence count.

Earlier released builds are separate and unchanged. Reproducible source and
verification reports are included. Kalms C2P is public domain; its readme is included.
'''
files={}
for mode in ['AGA','RTG']:files['Session/VK-Session-'+mode]=R/'build'/('VK-Session-'+mode)
sources=['vk_live_aga.s','vk_live_rtg.s','vk_display_integration.s','live_race_adapter.s','live_tick_bridge.s','live_clock.s','live_sky.s','sky_direct.s','live_affine.s','affine1x1.s','live_flyover.s','fresh_race.s','native_session.s','native_audio.s','session_results.s','session_font.i','hud_sprite2.s','driving_input.s','preview_input.s','race_frame1x1.s','row1x1.s','span1x1.s','scaler1x1.s','hud_composite.s','cockpit_composite.s','include/lvo/exec_lib.i']
for n in sources:files['Source/prototype/'+n]=R/'prototype'/n
for n in ['live_snapshot.i','snapshot_chip.bin','snapshot_fast.bin','race-layout.i','race-track-lut.bin','integration-hud-lut.bin','integration-cockpit-lut.bin','integration-palette.copper','integration-palette.rgb','rtg-palette32.bin','session_assets.i']:
 files['Source/build/'+n]=R/'build'/n
for pattern in ['session-track-*.bin','session-ai-*.bin','session-route-*.bin','menu-*.chunky','menu-*.copper','menu-*.rgb32','menu-*.rgb']:
 for p in (R/'build').glob(pattern):files['Source/build/'+p.name]=p
for n in ['normal/c2p1x1_8_c5_030.s','readme.txt']:files['Source/vendor/kalms-c2p/'+n]=R/'vendor/kalms-c2p'/n
for n in ['session-assets.json','native-session-verification.json','session-edge-verification.json','audio-request-verification.json','native-session-aga-smoke.json','native-session-rtg-smoke.json','native-session-aga-timeout.json','session-audio-verification.json','session-package-verification.json','NATIVE_SESSION_INTEGRATION.md']:
 files['Verification/'+n]=R/'analysis'/n
for n in ['cpu_hunks.py','prepare_session_assets.py','verify_native_session.py','verify_session_edges.py','verify_audio_requests.py','verify_session_audio_capture.py','verify_session_package.py','test_native_session.py','test_native_session_timeout.py','sdl_video_init_workaround.c']:
 files['Source/tools/'+n]=R/'tools'/n
out=R/'build/VK-Session-AGA-RTG-Preview.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('Session/README.txt',readme)
 z.writestr('Source/BUILD.txt','From Source, with vasm on PATH (all prepared assets included):\n'+''.join(f'vasmm68k_mot -quiet -m68030 -DFRESH_RACE=1 -DSTARTUP_FLYOVER=1 -DNATIVE_SESSION=1 -Fhunkexe -kick1hunks -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o VK-Session-{m} prototype/vk_live_{m.lower()}.s\n' for m in ['AGA','RTG'])+'\nThe large-BSS Kickstart 1.x warning does not apply to the required OS.\nPython verification uses unicorn and capstone. Asset regeneration requires the\nuser-supplied original game and captured state; neither is needed to assemble.\n')
 sums=[]
 for n,p in files.items():
  data=p.read_bytes();z.writestr(n,data);sums.append(hashlib.sha256(data).hexdigest()+'  '+n)
 z.writestr('SHA256SUMS.txt','\n'.join(sums)+'\n')
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
