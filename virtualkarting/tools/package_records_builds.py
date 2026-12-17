"""Package the records milestone, preserving the previously released preview.

Use its source manifest/prepared assets, replacing current sources and tools.
Rebuild both executables from the exact payload before writing the new archive.
"""
import hashlib, json, subprocess, tempfile, zipfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]
old = R/'build/VK-Session-AGA-RTG-Preview.zip'
assert hashlib.sha256(old.read_bytes()).hexdigest() == 'd4931174e4c6ee960321df765c2c7dabd4b79f3c4779bde622e59baa89508d8a'
payload = {}
with zipfile.ZipFile(old) as z:
    for name in z.namelist():
        if name.startswith('Source/') and name != 'Source/BUILD.txt':
            local = R/name.removeprefix('Source/')
            payload[name] = local.read_bytes() if local.is_file() else z.read(name)
for name in ['prototype/session_records.s', 'tools/verify_session_records.py',
             'tools/test_native_records_io.py', 'tools/package_records_builds.py']:
    payload['Source/'+name] = (R/name).read_bytes()
# These older packaging checks target the earlier release by design.
payload.pop('Source/tools/verify_session_package.py', None)
payload['Session/README.txt'] = b'''Virtual Karting - AGA / RTG records preview

Run VK-Records-AGA or VK-Records-RTG from a local folder. Assets are embedded.
This continues the session preview: kart/track selection, all three tracks and
both classes, original curved-sky flyover, countdown, race, HUD, sound and results.

New in this build
Best race laps and completed five-lap race times persist per track and class.
The results panel adds TRACK BEST for the current track/class lap record.
Records are collected at results, restart, return to selection, and Esc.
They are saved on normal exit, and loaded at the next launch. Quit with Esc
before closing the emulator to save new records. Captured-state personal bests
are cleared on a first launch; existing records from this build load normally.

Files vk-records.0 and vk-records.1 live beside the executable (PROGDIR:),
independently of the current directory. They alternate so the previous valid
save survives a partial write. Corrupt slots are rejected. Both backends share
records when launched from the same folder. Copy both files when moving saves.
A read-only folder stays playable; a DOS message reports a failed save on exit.
No record file access occurs during driving or results rendering.

Controls
  Selectors: Left/Right; Return or Space confirms.
  Flyover: Return/Space skips to the fresh race.
  Driving: Up accelerates, Down brakes, Left/Right steer.
  R: restart the same race without another flyover.
  M: return to kart/track selection.
  Results: R/Return restarts; M returns to selection.
  Esc: save changed records and quit to DOS.
  AGA: Tab switches PAL/NTSC; physics stays fixed at 50 Hz.

Display and requirements
68030+, 2 MB Chip / 8 MB Fast recommended. True 320x200 gameplay.
AGA: Kalms 030 C2P and double buffering. RTG: graphics.library v40 and a
320x200 8-bit mode, private exclusive screen and invisible pointer.
One C2P or WriteChunkyPixels presentation per frame. No new gameplay copies.
040/060, real hardware and other OS/cache configurations remain unverified.

Validation and remaining work
Both builds passed native AROS selection/driving/restart/menu/Esc checks.
CPU checks cover all six track/class combinations, flyovers, countdown,
restart, timeout, controlled lap/finish branches and equal AGA/RTG pixels.
Record comparisons match original code across all six combinations. Tests
cover save/reload, corrupted/truncated slots and failed writes. Actual AROS
DOS save/reload/recovery was checked with controlled results in a test harness.
These controlled checks do not replace a complete driven five-lap WinUAE race.

This remains a development preview. The original main/options/qualifying
menus and input devices beyond keyboard are not yet integrated. Qualifying
record slots are reserved; no qualifying mode is exposed. Audio listening
quality and full race progression still benefit from WinUAE testing.

Existing diagnostics remain beside the executable on exit: live-trace.bin,
session-status.bin, plus race-replay.planar (AGA), or live-rtg.chunky and
rtg-status.bin (RTG). Source and verification reports are included.
Earlier released archives are unchanged. Kalms C2P is public domain.
'''
commands = []
for mode in ['AGA','RTG']:
    name = 'VK-Records-'+mode
    payload['Session/'+name] = (R/'build'/name).read_bytes()
    commands.append(f'vasmm68k_mot -quiet -m68030 -DFRESH_RACE=1 -DSTARTUP_FLYOVER=1 -DNATIVE_SESSION=1 -Fhunkexe -kick1hunks -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o {name} prototype/vk_live_{mode.lower()}.s')
payload['Source/BUILD.txt'] = ('From Source, with vasm on PATH:\n'+'\n'.join(commands)+
    '\n\nAll prepared assets are included. The large-BSS Kickstart 1.x warning\n'
    'does not apply to the required OS 2+/3 environment. Python checks use\n'
    'unicorn/capstone and expect binaries under build/. Use VK_BUILD_PREFIX=\n'
    'VK-Records for the generic session/edge/native checks. Native AROS scripts\n'
    'require the separate emulator environment used during development.\n').encode()
for name in ['records-storage-verification.json','records-verification.json',
             'records-edge-verification.json','records-aga-smoke.json',
             'records-rtg-smoke.json','records-native-io.json','RECORDS_INTEGRATION.md']:
    payload['Verification/'+name] = (R/'analysis'/name).read_bytes()
proof = []
with tempfile.TemporaryDirectory(prefix='vk-records-package-',dir='/tmp') as tmp:
    source = Path(tmp)/'Source'
    for name,data in payload.items():
        if name.startswith('Source/'):
            dest = Path(tmp)/name; dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(data)
    for mode in ['AGA','RTG']:
        name = 'VK-Records-'+mode
        subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030',
            '-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-Fhunkexe',
            '-kick1hunks','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p',
            '-o',name,'prototype/vk_live_'+mode.lower()+'.s'],cwd=source,check=True)
        expected = payload['Session/'+name]
        assert (source/name).read_bytes() == expected
        digest = hashlib.sha256(expected).hexdigest()
        native = json.loads(payload[f'Verification/records-{mode.lower()}-smoke.json'])
        assert native['binary_sha256'] == digest
        proof.append(dict(mode=mode,bytes=len(expected),sha256=digest,
                          rebuild='byte-identical',native_check='same binary hash'))
proof_bytes = (json.dumps(proof,indent=2)+'\n').encode()
(R/'analysis/records-package-verification.json').write_bytes(proof_bytes)
payload['Verification/records-package-verification.json'] = proof_bytes
payload['SHA256SUMS.txt'] = ''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n'
                                  for name,data in sorted(payload.items())).encode()
out = R/'build/VK-Records-AGA-RTG-Preview.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for name,data in payload.items(): z.writestr(name,data)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for line in z.read('SHA256SUMS.txt').decode().splitlines():
        digest,name = line.split('  ',1)
        assert hashlib.sha256(z.read(name)).hexdigest() == digest
print(out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
