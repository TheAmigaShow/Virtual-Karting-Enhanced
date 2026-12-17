"""Visible-placement integration fixtures using an actual recovered object image.
Positions are deliberate test fixtures, not original gameplay coordinates.
"""
import json
import struct
import subprocess
import trace_winuae_frame as game
from race_frame_bridge import RaceFrameBridge
R = game.R
saved = {p:p.read_bytes() for p in (R/'build').glob('race-*.bin')}
saved[R/'build/race-layout.i'] = (R/'build/race-layout.i').read_bytes()
bridge = RaceFrameBridge(game)
bridge.out = R/'analysis/object-bridge-fixtures'
bridge.out.mkdir(exist_ok=True)
original = bytes.fromhex(game.sprites[0]['state'])
try:
    for case, (x,y,flags) in enumerate([(60,35,(1,0,0,0)),(-8,35,(1,0,1,0)),(145,88,(1,1,0,1)),(60,35,(1,0,1,1))]):
        state = bytearray(original)
        for off,value in [(24,0),(28,0),(32,x),(36,y)]:
            struct.pack_into('>i',state,off,value)
        state[76:80] = bytes(flags)
        objects = [dict(state=state.hex())]
        if case==3:
            second = bytearray(state)
            struct.pack_into('>i',second,32,x+10)
            second[76:80] = bytes((1,0,0,0))
            objects.append(dict(state=second.hex()))
        bridge.render(900+case,objects)
    assert all(r['object_pixels']>0 for r in bridge.results)
    report = json.loads((bridge.out/'report.json').read_text())
    report['scope'] = __doc__
    (bridge.out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-kick1hunks','-DOBJECT_FIXTURE=1','-Iprototype','-Iprototype/include','-Ivendor/kalms-c2p','-o','build/VK-Object-Fixture','prototype/vk_race_replay.s'],cwd=R,check=True)
    print(json.dumps(dict(visible_fixtures=len(bridge.results),object_pixels=[r['object_pixels'] for r in bridge.results],pixel_oracle='exact',guards='unchanged',draw_order='original submission order')))
finally:
    for path,data in saved.items():
        path.write_bytes(data)
