"""Replay original physics, camera and drawing from the supplied WinUAE state.

Diagnostic only: custom/CIA pages are inert, sound is not emulated, and decoded
controls are injected after the original hardware polling. No game files change.
"""
import sys
import collections
import hashlib
import json
import struct
from pathlib import Path

import trace_winuae_frame as game
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn.m68k_const import UC_M68K_REG_A7, UC_M68K_REG_PC, UC_M68K_REG_SR

u, base, R = game.u, game.base, game.R
u.mem_map(0xbf0000, 0x10000)
u.mem_map(0xdff000, 0x1000)
# Unpressed active-low fire buttons; other hardware reads remain diagnostic.
u.mem_write(0xbfe001, b'\xff')
slot, soft, stop = game.bases[20] + 8, 0x310000, 0x300000
history = collections.deque(maxlen=20)
reads = collections.Counter()
phase = 'coast'
control_calls = 0

def trace(uc, pc, size, data):
    global control_calls
    history.append(hex(pc))
    if pc == base + 0xf1a4:
        ptr = struct.unpack('>I', uc.mem_read(base+0x7146,4))[0]
        game.pre_object_frame = bytes(uc.mem_read(ptr,25600))
    if pc == base + 0xb8d6:
        control_calls += 1
        flags = [phase != 'brake', phase == 'brake', phase == 'left', phase == 'right']
        uc.mem_write(game.bases[25] + 0x587, bytes(255 if v else 0 for v in flags))
        uc.mem_write(game.bases[25] + 0x608, b'\0')

def hwread(uc, access, addr, size, value, data):
    reads[hex(addr)] += 1

u.hook_add(UC_HOOK_CODE, trace)
u.hook_add(UC_HOOK_MEM_READ, hwread, begin=0xbf0000, end=0xbfffff)
u.hook_add(UC_HOOK_MEM_READ, hwread, begin=0xdff000, end=0xdfffff)

def call(off):
    u.mem_write(slot, struct.pack('>I', soft))
    u.mem_write(soft, struct.pack('>I', stop))
    u.reg_write(UC_M68K_REG_SR, 0x2000)
    u.reg_write(UC_M68K_REG_A7, 0xdff1c9)
    u.emu_start(base + off, stop, count=1000000)
    assert u.reg_read(UC_M68K_REG_PC) == stop, (hex(off), list(history), dict(reads))
    assert struct.unpack('>I', u.mem_read(slot, 4))[0] == soft + 4

def longs(off, count=1):
    return struct.unpack('>' + 'i' * count, u.mem_read(base + off, count * 4))

def digest(data):
    return hashlib.sha256(data).hexdigest()

out = R / 'analysis/race-tick-replay'
out.mkdir(exist_ok=True)
palette = (R / 'analysis/candidate-palette.rgb').read_bytes()
frames = []
initial_camera = longs(0x8494, 5)
bridge = None
if '--compose' in sys.argv:
    from race_frame_bridge import RaceFrameBridge
    bridge = RaceFrameBridge(game)
for tick in range(72):
    phase = ('straight', 'left', 'right', 'brake')[tick // 18]
    call(0x87f2)
    call(0x8380)
    sprite_start = len(game.sprites)
    call(0xc410)
    buf = struct.unpack('>I', u.mem_read(base + 0x7146, 4))[0]
    frame = bytes(u.mem_read(buf, 25600))
    pixels = bytes(frame[y * 256 + 48 + x] for y in range(99, -1, -1) for x in range(160))
    # Preserve the actual evolving sprite payloads, not just the pointer table.
    assets = bytes(u.mem_read(0x122f0, 0x2e430 - 0x122f0))
    frames.append(dict(tick=tick, phase=phase, camera=longs(0x8494, 5),
                       steering=longs(0x941c)[0], throttle=longs(0x93e4)[0],
                       brake=longs(0x93ec)[0], frame_sha256=digest(pixels),
                       sprite_assets_sha256=digest(assets)))
    if tick % 6 == 0 or tick == 71:
        if bridge:
            bridge.render(tick, game.sprites[sprite_start:])
        (out / f'frame-{tick:03}.ppm').write_bytes(b'P6\n160 100\n255\n' + b''.join(palette[v*3:v*3+3] for v in pixels))
        (out / f'frame-{tick:03}.buffer').write_bytes(frame)
        (out / f'frame-{tick:03}.sprites').write_bytes(assets)
report = dict(scope=__doc__, initial_camera=initial_camera, ticks=len(frames),
              control_calls=control_calls, hardware_reads=dict(reads), frames=frames)
(out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
assert control_calls == len(frames), control_calls
assert len({tuple(f['camera']) for f in frames}) > 1
assert len({f['frame_sha256'] for f in frames}) > 1
print(json.dumps(dict(ticks=len(frames), control_calls=control_calls,
    unique_cameras=len({tuple(f['camera']) for f in frames}),
    unique_frames=len({f['frame_sha256'] for f in frames}),
    unique_sprite_assets=len({f['sprite_assets_sha256'] for f in frames}))))
# Audit each captured HUD list separately, excluding unrelated Chip RAM changes.
heads = struct.unpack('>8I', (R / 'build/integration-heads.bin').read_bytes())
channels = []
for channel, head in enumerate(heads):
    hashes, counts = [], []
    for path in sorted(out.glob('frame-*.sprites')):
        assets, p, payload, count = path.read_bytes(), head, bytearray(), 0
        for _ in range(64):
            pos = struct.unpack_from('>H', assets, p)[0]
            ctl = struct.unpack_from('>H', assets, p + 8)[0]
            y, end = (pos >> 8) | ((ctl & 4) << 6), (ctl >> 8) | ((ctl & 2) << 7)
            if end <= y:
                break
            assert not ctl & 128
            size = (end - y + 1) * 16
            assert p + size <= len(assets)
            payload.extend(assets[p:p + size])
            p += size
            count += 1
        hashes.append(digest(payload))
        counts.append(count)
    channels.append(dict(channel=channel, segments=sorted(set(counts)), unique_payloads=len(set(hashes))))
assert any(c['unique_payloads'] > 1 for c in channels)
assert min(f['steering'] for f in frames) < 0 < max(f['steering'] for f in frames)
(out / 'hud-changes.json').write_text(json.dumps(channels, indent=2) + '\n')
